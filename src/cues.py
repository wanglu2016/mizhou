"""Read the named tracks from Blender's authoring session."""
import json
cues={}
for tag,prefix in [('audience','乡人'),('dogs','黄犬'),('rabbit','草兔'),('birds','苍鹰'),('flags','随骑 · 皂旗'),('horses','随骑')]:
 cues[tag]=[serial for serial,(idx,o,fn) in enumerate(ani) if models[idx].name.startswith(prefix)]
assert len(cues['horses'])==len(routes) and cues['birds'] and cues['dogs']
# Choose a standing observer close to the village entrance.
cues['watcher']=min(cues['audience'],key=lambda j:abs(ani[j][2](22).translation.x))
cues['shots']=shots
cues['duration']=60
cues['fps']=24
cues['eyeHeight']=1.575
cues['seed']=1075
Path('cues.json').write_text(json.dumps(cues,ensure_ascii=False,indent=2))
