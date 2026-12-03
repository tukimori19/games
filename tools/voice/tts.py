import sys, glob, json
from voicevox_core.blocking import Onnxruntime, OpenJtalk, Synthesizer, VoiceModelFile

libs = sorted(glob.glob('/home/claude/vv/voicevox_onnxruntime-linux-x64-*/lib/libvoicevox_onnxruntime.so*'))
ort = None
for l in reversed(libs):
    try:
        ort = Onnxruntime.load_once(filename=l); print('ort', l); break
    except Exception as e:
        print('fail', l, e)
syn = Synthesizer(ort, OpenJtalk('/home/claude/vv/open_jtalk_dic_utf_8-1.11'))
style = None
with VoiceModelFile.open('/home/claude/vv/0.vvm') as m:
    for c in m.metas:
        if 'ずんだもん' in c.name:
            print(c.name, [(s.name, s.id) for s in c.styles])
            style = next(s.id for s in c.styles if s.name == 'ノーマル')
    syn.load_voice_model(m)
lines = json.load(open(sys.argv[1]))
for i, t in enumerate(lines, 1):
    q = syn.create_audio_query(t, style)
    q.speed_scale = 1.1
    wav = syn.synthesis(q, style)
    open(f'/home/claude/vv/z{i:02d}.wav', 'wb').write(wav)
    print('ok', i, t)
