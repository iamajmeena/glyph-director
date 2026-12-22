import copy,json,tempfile,unittest,wave
from pathlib import Path
from unittest.mock import patch
from glyph_auto.direct_voice import inspect_otio,write_wave

class DirectVoiceTests(unittest.TestCase):
 def fixture(self,path):
  def time(v):return {'rate':24,'value':v}
  def span(start,length):return {'start_time':time(start),'duration':time(length)}
  clip={'OTIO_SCHEMA':'Clip.2','enabled':True,'source_range':span(0,24),
        'metadata':{'Resolve_OTIO':{'Channels':[{'Source Track ID':0,'Source Channel ID':0}]}},
        'effects':[{'OTIO_SCHEMA':'Effect.1','metadata':{'Resolve_OTIO':{'Type':62,'Enabled':True,'Parameters':[]}}}],
        'media_references':{'DEFAULT_MEDIA':{'OTIO_SCHEMA':'ExternalReference.1','target_url':str(path),'available_range':span(0,24)}}}
  return {'tracks':{'children':[{'kind':'Audio','enabled':True,'effects':[],'source_range':None,
                                'children':[{'OTIO_SCHEMA':'Gap.1','source_range':span(0,14)},clip]}]}}
 def test_plain_voice_preserves_timeline_gap(self):
  with tempfile.TemporaryDirectory() as d:
   path=Path(d)/'voice.wav';path.write_bytes(b'test')
   source=inspect_otio(self.fixture(path))
   self.assertAlmostEqual(source['offset_seconds'],14/24)
   self.assertEqual(source['duration_seconds'],1)
 def test_retime_and_gain_and_custom_channel_map_fall_back(self):
  with tempfile.TemporaryDirectory() as d:
   path=Path(d)/'voice.wav';path.write_bytes(b'test');base=self.fixture(path)
   for kind in ('retime','gain','channel','trim','tracks'):
    x=copy.deepcopy(base);clip=x['tracks']['children'][0]['children'][1]
    if kind=='retime':clip['effects'].append({'OTIO_SCHEMA':'LinearTimeWarp.1','time_scalar':.5})
    if kind=='gain':clip['effects'][0]['metadata']['Resolve_OTIO']['Parameters']=[{'Parameter ID':'gain','Parameter Value':-10}]
    if kind=='channel':clip['metadata']['Resolve_OTIO']['Channels'][0]['Source Channel ID']=2
    if kind=='trim':clip['source_range']['start_time']['value']=2
    if kind=='tracks':x['tracks']['children'].append(copy.deepcopy(x['tracks']['children'][0]))
    with self.subTest(kind=kind),self.assertRaises(ValueError):inspect_otio(x)
 def test_direct_wave_has_exact_lead_and_no_extra_tail(self):
  import numpy as np
  with tempfile.TemporaryDirectory() as d,patch('faster_whisper.audio.decode_audio',return_value=np.full(16000,.25,dtype=np.float32)):
   source={'path':'voice.wav','duration_seconds':1,'offset_seconds':14/24,
           'context':{'fps':'24','timeline_start':86400,'content_end':86438}}
   result=write_wave(source,d)
   with wave.open(result['audio_path'],'rb') as f:
    self.assertEqual(f.getnframes(),25333);self.assertEqual(f.getframerate(),16000)
    samples=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')
   self.assertTrue(np.all(samples[:9333]==0));self.assertTrue(np.all(samples[9333:]==8192))
 def test_decoded_duration_mismatch_is_not_silently_used(self):
  import numpy as np
  with tempfile.TemporaryDirectory() as d,patch('faster_whisper.audio.decode_audio',return_value=np.zeros(32000)):
   with self.assertRaises(ValueError):write_wave({'path':'voice.wav','duration_seconds':1,'offset_seconds':0,
      'context':{'fps':'24','timeline_start':0,'content_end':24}},d)
