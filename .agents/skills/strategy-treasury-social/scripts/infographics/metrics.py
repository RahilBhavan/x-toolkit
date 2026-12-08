# design-owner: client:Strategy because this supports its treasury visual checks.
"""Measure real Pango glyph/advance bounds in pixels, matching librsvg's font path."""
import ctypes as C
from functools import lru_cache
class Rect(C.Structure):_fields_=[(x,C.c_int) for x in ['x','y','width','height']]
@lru_cache(maxsize=1)
def api():
 # Linux sonames first, then whatever the platform's loader finds (macOS Homebrew: libpango-1.0.0.dylib, ...).
 import ctypes.util
 def lib(soname,name):
  for cand in [soname,ctypes.util.find_library(name),f'/opt/homebrew/lib/lib{name}.dylib',f'/usr/local/lib/lib{name}.dylib']:
   if cand:
    try:return C.CDLL(cand)
    except OSError:pass
  raise OSError(f'{name} not found: install Pango/Cairo (e.g. brew install pango)')
 cairo=lib('libcairo.so.2','cairo');pc=lib('libpangocairo-1.0.so.0','pangocairo-1.0');p=lib('libpango-1.0.so.0','pango-1.0');g=lib('libgobject-2.0.so.0','gobject-2.0')
 def bind(lib,name,args,result):
  f=getattr(lib,name);f.argtypes=args;f.restype=result;return f
 ptr=C.c_void_p;integer=C.c_int
 bind(cairo,'cairo_image_surface_create',[integer,integer,integer],ptr);bind(cairo,'cairo_create',[ptr],ptr)
 bind(cairo,'cairo_destroy',[ptr],None);bind(cairo,'cairo_surface_destroy',[ptr],None)
 bind(pc,'pango_cairo_create_layout',[ptr],ptr);bind(p,'pango_font_description_new',[],ptr)
 bind(p,'pango_font_description_set_family',[ptr,C.c_char_p],None);bind(p,'pango_font_description_set_weight',[ptr,integer],None)
 bind(p,'pango_font_description_set_absolute_size',[ptr,C.c_double],None);bind(p,'pango_layout_set_font_description',[ptr,ptr],None)
 bind(p,'pango_layout_set_text',[ptr,C.c_char_p,integer],None);bind(p,'pango_layout_get_pixel_extents',[ptr,C.POINTER(Rect),C.POINTER(Rect)],None)
 bind(p,'pango_layout_get_baseline',[ptr],integer);bind(p,'pango_font_description_free',[ptr],None);bind(g,'g_object_unref',[ptr],None)
 return cairo,pc,p,g
@lru_cache(maxsize=1000)
def measure(value,size,weight=400):
 cairo,pc,p,g=api();surface=cairo.cairo_image_surface_create(0,1,1);cr=cairo.cairo_create(surface);layout=pc.pango_cairo_create_layout(cr);font=p.pango_font_description_new()
 try:
  p.pango_font_description_set_family(font,b'Inter');p.pango_font_description_set_weight(font,weight);p.pango_font_description_set_absolute_size(font,size*1024)
  p.pango_layout_set_font_description(layout,font);p.pango_layout_set_text(layout,str(value).encode(),-1);ink,logical=Rect(),Rect();p.pango_layout_get_pixel_extents(layout,C.byref(ink),C.byref(logical))
  return {'advance':logical.width,'ink':[ink.x,ink.y,ink.width,ink.height],'baseline':p.pango_layout_get_baseline(layout)/1024}
 finally:p.pango_font_description_free(font);g.g_object_unref(layout);cairo.cairo_destroy(cr);cairo.cairo_surface_destroy(surface)
