from geom import *
from early import *
from nave import nave
builtin=['lamp','wood','teresa','nave','chains','bench','schools']
def prep(s):
 reset()
 if s=='museum':
  import funicular
  funicular.model()
  export(s)
  funicular.room()
  export(s,False)
  return
 if s in builtin:
  if s=='schools':
   from school import schools
   schools()
  elif s in ['chains','bench']:
   import studies
   getattr(studies,s)()
  else:globals()[s]()
  export(s)
  if s=='lamp':
   from plaza import plaza
   plaza();export(s,False)
  if s=='schools':stage(3.38);export(s,False)
  return
 raise ValueError(s)
