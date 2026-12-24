"""Plants and stones for Shaggy Cat 3D (DS), where they are flat pictures that turn to the lens: python flats.py out_dir"""
from blocks import *
L=[('tree',{},4.7,4.7,128,128),('bush',{},2.9,1.45,64,32),('pine',{},2.6,5.2,64,128),('rock',{},3.0,1.5,64,32),('palm',{},4.4,4.4,128,128),('tulips',{},2.0,2.0,64,64),('sunflower',{},1.5,3.0,32,64)]
if __name__=='__main__':
    d=sys.argv[1]; os.makedirs(d,exist_ok=True)
    for n,k,w,h,W,H in L:
        if len(sys.argv)>2 and n not in sys.argv[2:]: continue
        begin(64); key(); TH.ALL[n]((0,0,0),0,1.,**k); c=bpy.context.scene.camera; c and bpy.data.objects.remove(c); camera(0,h/2-.06,w,6); shoot(W*4,H*4,f'{d}/flat_{n}.png')
