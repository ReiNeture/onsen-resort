"""只重寫 public/data/materials.json（改了 onsen.py 的材質表之後執行）"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib'))
from onsen import *; dump_materials()
