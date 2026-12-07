# Forensics | small-pieces (100)
Run `grep /api/export access.log`. Look for repeated requests with changing encoded values and numeric indices. Group by source and endpoint. Here 185.28.23.187 used curl/8.5.0 six times. Timestamp order (3,5,0,4,2,1) scrambles the message. Sort numerically, join d, restore padding and verify by re-encoding.


Run `python Solver-Scripts/small_pieces.py access.log` with Python 3 on the supplied challenge log. SHA-256 3583e65484e9f9a065667b3765b8e56f401c0fbed98166917088e85427a20a49  upload/access.log

All six indices were unique. Strict Base64 decoding and re-encoding verified HVM{th3_w4tch_c4ught_1t_4t_9_02} locally. Platform acceptance unknown. No failed attempts recorded. Legitimate chunked transfers can look similar. Filter mixed sessions before using this six-part solver. Keep the handout private.
