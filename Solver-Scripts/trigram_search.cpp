#include<bits/stdc++.h>
using namespace std;
double w[456976];
int main(int argc,char**argv){
 if(argc!=2)return 1;
 ifstream f(argv[1]);string s((istreambuf_iterator<char>(f)),{});vector<int> c;
 if(s.find("zjlel{")==string::npos)return 2;
 for(char x:s)if(x>='a'&&x<='z')c.push_back(x-'a');
 int h=0;char x;while(cin.get(x))if(isalpha((unsigned char)x))w[h=(h*26+tolower(x)-97)%456976]++;
 for(auto &v:w)v=log(v+.1);
 mt19937 g(42);double best=-1e99;
 for(int run=0;run<10;run++){
 int k[3][26];for(auto &a:k){iota(a,a+26,0);shuffle(a,a+26,g);}
 auto score=[&](){double t=0;int h=0;for(int i=0;i<c.size();i++){h=(26*h+k[i%3][c[i]])%456976;if(i>=3)t+=w[h];}return t;};
 bool lock[3][26]={};for(int i=0;i<5;i++){int j=count_if(s.begin(),s.begin()+s.find("zjlel{"),[](char x){return x>=97&&x<=122;})+i;auto &a=k[j%3];swap(a[c[j]],*find(a,a+26,"lactf"[i]-97));lock[j%3][c[j]]=true;}
 double t=score();
 for(int j=0;j<90000;j++){
 int r=g()%3,a=g()%26,b=g()%26;if(lock[r][a]||lock[r][b])continue;swap(k[r][a],k[r][b]);double u=score();
 if(u-t>log((g()+1.0)/4294967297.)*17*exp(-j/17000.))t=u;else swap(k[r][a],k[r][b]);}
 if(t>best){best=t;for(auto &a:k){for(int v:a)cout<<char(97+v);cout<<endl;}int i=0;for(char x:s){if(x>='a'&&x<='z'){x=97+k[i%3][x-97];i++;}cout<<x;}cout<<endl;}
 }}
