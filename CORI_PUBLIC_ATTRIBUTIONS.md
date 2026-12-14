# CORI voice — public redistribution attribution draft

**Status:** NOT a completed public licence bundle. Do not publish the
WASM/JavaScript/data binaries until corresponding source, complete notices,
build scripts and licence obligations have been reviewed and satisfied.

## Selected CORI voice

- Voice/reader: **Cori Samuel**, a LibriVox volunteer.
- Model family: **Piper / rhasspy-piper-voices**.
- Pinned selected revision:
  https://huggingface.co/rhasspy/piper-voices/tree/58a8b9408e89ae616f72cdef2df05ebce43aa58d/en/en_GB/cori/medium
- Selected model card:
  https://huggingface.co/rhasspy/piper-voices/blob/58a8b9408e89ae616f72cdef2df05ebce43aa58d/en/en_GB/cori/medium/MODEL_CARD
- Selected dataset credited by the model card: **Hi-Fi Multi-Speaker
  English TTS Dataset** (NVIDIA Corporation; Bakhturina, Lavrukhin,
  Ginsburg and Zhang, Interspeech 2021), described as CC BY 4.0.
  Licence: https://creativecommons.org/licenses/by/4.0/
- Model/config are intended to be distributed unmodified; the source
  adapter is separate. No endorsement by the authors is implied.

The model card, repository metadata and dataset licence do not,
individually, prove the exact weight distribution's full terms. Preserve
each relevant licence and upstream attribution; independently confirm
rights and scope for the pinned weights.

## Speech runtime

- **ONNX Runtime Web 1.17.3**: Microsoft's MIT licence and
  ThirdPartyNotices.txt for this exact version:
  https://github.com/microsoft/onnxruntime/blob/v1.17.3/LICENSE
  https://github.com/microsoft/onnxruntime/blob/v1.17.3/ThirdPartyNotices.txt
- **@diffusionstudio/piper-wasm 1.0.0**: wrapper/package claims MIT,
  but embedded Piper phonemizer / **eSpeak NG** is GPL-covered.
  The package label does not override the components' own obligations.
- **eSpeak NG**: GPLv3; see
  https://github.com/rhasspy/espeak-ng/blob/0f65aa301e0d6bae5e172cc74197d32a6182200f/COPYING
- Candidate pinned source commits are recorded in
  `tools/cori-source-lock.json`, with a candidate checkout procedure
  `tools/prepare_cori_source_tree.py`.

## Before publicly distributing the speech binaries

1. Rebuild the actual phonemizer JS/WASM/data using exactly pinned,
   audited sources and all applied patches/build tooling, or prove the
   matching complete corresponding source for the previous npm assets.
2. Verify the actual outputs' cryptographic hashes, binary provenance,
   phoneme mapping, CORI playback and sandbox restrictions.
3. Publish any required full corresponding source/build/install scripts
   under appropriate licences alongside the distributed binaries, and
   provide proper attributions and no-warranty notices.
4. Check the model licence terms and notices for the exact pinned weights.
5. Do not assume that this draft substitutes for the original licences
   or resolves all redistribution requirements.

These are release controls, not permission to publish.
