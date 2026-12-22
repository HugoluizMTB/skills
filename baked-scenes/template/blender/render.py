# python blender/render.py <cena>   (PCT=36 SPP=8 para previa, SO=lan para um grupo so)
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import scenes
from lib import render
n=sys.argv[1];render(n,getattr(scenes,n)(),W=1440,H=1152,spp=30)
