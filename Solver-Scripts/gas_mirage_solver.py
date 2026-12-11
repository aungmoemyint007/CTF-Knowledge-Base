"""Gas Mirage offline solver. Requires Python 3 and Debian's libnettle8."""
import ctypes
import sys
import zipfile

with zipfile.ZipFile(sys.argv[1]) as archive:
    code = bytes.fromhex(archive.read("bytecode.txt").decode().strip()[2:])

permute = ctypes.CDLL("libnettle.so.8").nettle_sha3_permute


def keccak_word(data):
    assert len(data) == 32
    state = ctypes.create_string_buffer(data + b"\x01" + bytes(102) + b"\x80" + bytes(64), 200)
    permute(state)
    return state.raw[:32]


def memory_cost(words):
    return 3 * words + words * words // 512


def frame(data, gas, inner, trace):
    """Interpret just the supplied runtime's opcodes and warm self-call."""
    stack = []
    memory = bytearray()
    pc = 0
    pop = stack.pop
    push = stack.append

    def charge(cost):
        nonlocal gas
        gas -= cost
        if gas < 0:
            raise ValueError("out of gas")

    def expand(end):
        words = (end + 31) // 32
        old = len(memory) // 32
        if words > old:
            charge(memory_cost(words) - memory_cost(old))
            memory.extend(bytes(32 * (words - old)))

    cheap = {0x30, 0x33, 0x36, 0x5a, 0x5f}
    for _ in range(10000):
        op = code[pc]
        pc += 1
        if op == 0:
            trace.append("outer STOP")
            return gas
        if op == 0xfd:
            raise ValueError("revert")
        if op == 0xf3:
            assert inner and pop() == pop() == 0
            trace.append("inner RETURN")
            return gas
        if op == 0xf1:
            requested, address, value, offset, size, out, out_size = [pop() for _ in range(7)]
            assert (address, value, offset, size, out, out_size) == (1, 0, 0, 8, 0, 0)
            charge(100)
            forwarded = min(requested, gas - gas // 64)
            gas += frame(bytes(memory[:8]), forwarded, True, trace) - forwarded
            push(1)
            continue
        if op == 0xa0:
            offset, size = pop(), pop()
            charge(375 + 8 * size)
            trace.append(bytes(memory[offset:offset+size]).decode())
            continue
        costs = {2: 5, 0x20: 30, 0x50: 2, 0x56: 8, 0x57: 10, 0x5b: 1}
        charge(2 if op in cheap else costs.get(op, 3))
        if 0x60 <= op <= 0x7f:
            width = op - 0x5f
            push(int.from_bytes(code[pc:pc+width], "big"))
            pc += width
        elif 0x80 <= op <= 0x8f:
            push(stack[-(op-0x7f)])
        elif 0x90 <= op <= 0x9f:
            i = -(op-0x8e)
            stack[-1], stack[i] = stack[i], stack[-1]
        elif op in (1, 2, 3, 0x10, 0x11, 0x14, 0x16, 0x18, 0x1c):
            a, b = pop(), pop()
            result = {1: a+b, 2: a*b, 3: a-b, 0x10: int(a<b), 0x11: int(a>b),
                      0x14: int(a==b), 0x16: a&b, 0x18: a^b, 0x1c: b >> min(a, 256)}
            push(result[op] % (1 << 256))
        elif op == 0x15:
            push(int(pop() == 0))
        elif op == 0x20:
            offset, size = pop(), pop()
            assert size == 32
            expand(offset + size)
            charge(6)
            push(int.from_bytes(keccak_word(bytes(memory[offset:offset+size])), "big"))
        elif op in (0x30, 0x33):
            push(1 if op == 0x30 or inner else 2)
        elif op == 0x35:
            offset = pop()
            push(int.from_bytes(data[offset:offset+32].ljust(32, b"\0"), "big"))
        elif op == 0x36:
            push(len(data))
        elif op == 0x37:
            dest, src, size = pop(), pop(), pop()
            expand(dest + size)
            charge(3 * ((size+31)//32))
            memory[dest:dest+size] = data[src:src+size]
        elif op == 0x50:
            pop()
        elif op in (0x52, 0x53):
            dest, value = pop(), pop()
            size = 32 if op == 0x52 else 1
            expand(dest + size)
            memory[dest:dest+size] = value.to_bytes(32, "big")[-size:]
        elif op in (0x56, 0x57):
            dest = pop()
            if op == 0x56 or pop():
                assert code[dest] == 0x5b
                pc = dest
        elif op == 0x5a:
            push(gas)
            if pc == 0x5f:
                trace.append(f"outer GAS {gas}")
        elif op == 0x5f:
            push(0)
        elif op != 0x5b:
            raise ValueError(hex(op))
    raise ValueError("step limit")


for low in range(65536):
    words = (low & 1023) + 1
    if low ^ (8 + memory_cost(words)) ^ 0x1ce0 == 0x48:
        break
else:
    raise ValueError("no matching jump")

upper = 3000
first = upper << 16 | low
second = ((first ^ (first >> 8)) & 0xffffff) << 8
data = first.to_bytes(4, "big") + second.to_bytes(4, "big")
intrinsic = 21000 + sum(16 if byte else 4 for byte in data)
for limit in range(intrinsic + memory_cost(words) + upper, 40000):
    trace = []
    try:
        frame(data, limit - intrinsic, False, trace)
    except ValueError:
        continue
    assert trace[0] == "inner RETURN" and trace[-1] == "outer STOP"
    print(data.hex(), limit, trace)
    break
else:
    raise ValueError("no accepted gas limit")
