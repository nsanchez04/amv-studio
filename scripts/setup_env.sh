#!/bin/bash
# amv-studio: tools, models and fonts for Midnight Coup AMV sessions (CPU). Never blocks session start;
# anything that failed shows up in: python -m amv doctor
export PIP_ROOT_USER_ACTION=ignore
command -v ffmpeg >/dev/null || (apt-get update -q && apt-get install -y -q ffmpeg) || echo "WARN ffmpeg"
pip install -q --index-url https://download.pytorch.org/whl/cpu torch torchaudio || echo "WARN torch"
# the pytorch.org wheel host can be blocked: then fall back to the newest PyPI torchaudio without deps
# (forced_align / MMS_FA and DeepFilterNet only need its Python parts; checked with torch 2.15 + torchaudio 2.11.1)
python3 -c "import torchaudio" 2>/dev/null || pip install -q --no-deps torchaudio || echo "WARN torchaudio"
pip install -q librosa soundfile demucs openai-whisper opencv-python-headless onnxruntime \
  "audio-separator[cpu]" audioread loguru appdirs pyyaml matplotlib || echo "WARN pip"
# DeepFilterNet: with deps it tries to build an old scipy (no gfortran) -> no-deps + patch its torchaudio import
pip install -q --no-deps deepfilternet deepfilterlib || echo "WARN deepfilternet"
DFIO=$(python3 -c "import importlib.util as u; print(u.find_spec('df').submodule_search_locations[0])")/io.py
OLD='^from torchaudio.backend.common import AudioMetaData$'
NEW='try:\n    from torchaudio.backend.common import AudioMetaData\nexcept ImportError:\n    AudioMetaData = object'
grep -q "except ImportError" "$DFIO" || sed -i "s/$OLD/$NEW/" "$DFIO"
# DeepFilterNet3 weights (github.com zip 403s; raw.githubusercontent.com works)
mkdir -p ~/.cache/DeepFilterNet && cd ~/.cache/DeepFilterNet
[ -d DeepFilterNet3 ] || { curl -sSLf -o DF3.zip https://raw.githubusercontent.com/Rikorose/DeepFilterNet/main/models/DeepFilterNet3.zip && unzip -oq DF3.zip && rm -f DF3.zip; } || echo "WARN DF3"
cd - >/dev/null
python3 -c "from demucs.pretrained import get_model; get_model('htdemucs'); get_model('htdemucs_ft')" || echo "WARN demucs"
python3 -c "import whisper; whisper.load_model('small.en')" || echo "WARN whisper"
python3 -c "import torchaudio; torchaudio.pipelines.MMS_FA.get_model()" || echo "WARN mms"
mkdir -p /opt/amv/models /opt/amv/fonts
[ -f /opt/amv/models/model_bs_roformer_ep_317_sdr_12.9755.ckpt ] || audio-separator --download_model_only \
  -m model_bs_roformer_ep_317_sdr_12.9755.ckpt --model_file_dir /opt/amv/models || echo "WARN roformer"
G=https://raw.githubusercontent.com/google/fonts/main
cd /opt/amv/fonts
for f in ofl/anton/Anton-Regular.ttf apache/specialelite/SpecialElite-Regular.ttf ofl/delagothicone/DelaGothicOne-Regular.ttf \
  ofl/spacemono/SpaceMono-Regular.ttf ofl/spacemono/SpaceMono-Bold.ttf ofl/shipporiminchob1/ShipporiMinchoB1-ExtraBold.ttf \
  ofl/shipporiminchob1/ShipporiMinchoB1-Bold.ttf ofl/instrumentserif/InstrumentSerif-Regular.ttf \
  ofl/instrumentserif/InstrumentSerif-Italic.ttf ofl/rajdhani/Rajdhani-Bold.ttf ofl/rajdhani/Rajdhani-SemiBold.ttf \
  ofl/rajdhani/Rajdhani-Medium.ttf; do [ -f "$(basename $f)" ] || curl -sSLfO "$G/$f" || echo "WARN font $f"; done
[ -f Unbounded-Variable.ttf ] || curl -sSLf -o Unbounded-Variable.ttf "$G/ofl/unbounded/Unbounded%5Bwght%5D.ttf"
cd - >/dev/null
echo "amv-studio setup done"
