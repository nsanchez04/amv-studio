#!/bin/bash
# Installs everything an AMV session needs (CPU only). Idempotent; ~5 min on a fresh container.
# The cloud environment "amv-studio" runs the same steps as its setup script.
set -e
export PIP_ROOT_USER_ACTION=ignore
command -v ffmpeg >/dev/null || (apt-get update -q && apt-get install -y -q ffmpeg)
python3 -c "import torch, torchaudio" 2>/dev/null || \
  pip install -q --index-url https://download.pytorch.org/whl/cpu torch torchaudio
pip install -q librosa soundfile demucs openai-whisper opencv-python-headless onnxruntime \
  "audio-separator[cpu]" audioread loguru appdirs pyyaml matplotlib
# DeepFilterNet: with deps it tries to build an old scipy (no gfortran) -> no-deps, and patch its torchaudio import
pip install -q --no-deps deepfilternet deepfilterlib
DFIO=$(python3 -c "import importlib.util as u; print(u.find_spec('df').submodule_search_locations[0])")/io.py
OLD='^from torchaudio.backend.common import AudioMetaData$'
NEW='try:\n    from torchaudio.backend.common import AudioMetaData\nexcept ImportError:\n    AudioMetaData = object'
grep -q "except ImportError" "$DFIO" || sed -i "s/$OLD/$NEW/" "$DFIO"
# DeepFilterNet3 weights: github.com release zip 403s, raw.githubusercontent.com works
if [ ! -d ~/.cache/DeepFilterNet/DeepFilterNet3 ]; then
  mkdir -p ~/.cache/DeepFilterNet && cd ~/.cache/DeepFilterNet
  curl -sSLf -o DF3.zip https://raw.githubusercontent.com/Rikorose/DeepFilterNet/main/models/DeepFilterNet3.zip
  unzip -oq DF3.zip && rm DF3.zip && cd - >/dev/null
fi
# models: demucs htdemucs + htdemucs_ft, whisper small.en, MMS_FA, BS-RoFormer
python3 -c "from demucs.pretrained import get_model; get_model('htdemucs'); get_model('htdemucs_ft')"
python3 -c "import whisper; whisper.load_model('small.en')"
python3 -c "import torchaudio; torchaudio.pipelines.MMS_FA.get_model()"
mkdir -p /opt/amv/models /opt/amv/fonts
[ -f /opt/amv/models/model_bs_roformer_ep_317_sdr_12.9755.ckpt ] || \
  audio-separator --download_model_only -m model_bs_roformer_ep_317_sdr_12.9755.ckpt --model_file_dir /opt/amv/models
# fonts (Google Fonts repo)
G=https://raw.githubusercontent.com/google/fonts/main
cd /opt/amv/fonts
for f in ofl/anton/Anton-Regular.ttf apache/specialelite/SpecialElite-Regular.ttf ofl/delagothicone/DelaGothicOne-Regular.ttf \
  ofl/spacemono/SpaceMono-Regular.ttf ofl/spacemono/SpaceMono-Bold.ttf ofl/shipporiminchob1/ShipporiMinchoB1-ExtraBold.ttf \
  ofl/shipporiminchob1/ShipporiMinchoB1-Bold.ttf ofl/instrumentserif/InstrumentSerif-Regular.ttf \
  ofl/instrumentserif/InstrumentSerif-Italic.ttf ofl/rajdhani/Rajdhani-Bold.ttf ofl/rajdhani/Rajdhani-SemiBold.ttf \
  ofl/rajdhani/Rajdhani-Medium.ttf; do [ -f "$(basename $f)" ] || curl -sSLfO "$G/$f"; done
[ -f Unbounded-Variable.ttf ] || curl -sSLf -o Unbounded-Variable.ttf "$G/ofl/unbounded/Unbounded%5Bwght%5D.ttf"
cd - >/dev/null
echo "amv-studio setup done"
