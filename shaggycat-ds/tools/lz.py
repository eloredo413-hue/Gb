"""Packing. pack(): deflate, much smaller, unpacked by unz() in common/eng.c (type 5Ah, then the size). old(): LZ77 for the BIOS (type 10h). Never copies from the byte just before, so that it can also be unpacked straight to video memory."""
import struct,subprocess,os,tempfile,hashlib
CC=os.path.join(tempfile.gettempdir(),'lzpack_'+str(os.getuid()))
SRC=r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(){static unsigned char a[1<<24],o[1<<25];int n=fread(a,1,sizeof a,stdin),i=0,k=0;static int head[65536],prev[1<<24];memset(head,-1,sizeof head);o[k++]=0x10;o[k++]=n;o[k++]=n>>8;o[k++]=n>>16;int f=0,b=8;
while(i<n){if(b==8){f=k++;o[f]=0;b=0;}int L=0,D=0;if(i+3<=n){int h=(a[i]*33*33+a[i+1]*33+a[i+2])&65535;int c=0;for(int p=head[h];p>=0&&i-p<=4096&&c<512;p=prev[p],c++){if(i-p<2)continue;int l=0;while(l<18&&i+l<n&&a[p+l]==a[i+l])l++;if(l>L){L=l;D=i-p;if(l==18)break;}}}
int s=1;if(L>=3){o[f]|=128>>b;o[k++]=(L-3)<<4|(D-1)>>8;o[k++]=D-1;s=L;}else o[k++]=a[i];b++;while(s--){if(i+3<=n){int h=(a[i]*33*33+a[i+1]*33+a[i+2])&65535;prev[i]=head[h];head[h]=i;}i++;}}
while(k&3)o[k++]=0;fwrite(o,1,k,stdout);}'''
def pack(b):
    import zlib
    b=bytes(b); best=min((lambda c:c.compress(b)+c.flush())(zlib.compressobj(9,8,-15,9,q)) for q in(0,1)); 
    for q in(0,1):
        c=zlib.compressobj(9,8,-15,9,q); z=c.compress(b)+c.flush(); best=z if len(z)<len(best) else best
    o=struct.pack('<I',0x5a|len(b)<<8)+best; return o+b'\0'*(-len(o)%4)
def old(b):
    p=CC+'_'+hashlib.md5(SRC.encode()).hexdigest()[:8]
    if not os.path.exists(p):
        q=p+str(os.getpid()); subprocess.run(['gcc','-O2','-w','-x','c','-','-o',q],input=SRC.encode(),check=True); os.replace(q,p)
    return subprocess.run([p],input=b,capture_output=True,check=True).stdout
