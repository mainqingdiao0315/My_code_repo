# Third-Party Notices

This file records third-party source, model artifacts, and major runtime components
incorporated into the source tree or distributed with packaged releases.  A license
label below is recorded only when it is declared by the pinned upstream source or
package publisher.  It is not inferred from a neighboring repository, paper, author,
or file name.

## Distribution inventory

The current source may be used for development and local verification. Any packaged
redistribution must retain the machine-readable inventory below:

- `VERIFIED` — the pinned upstream declares a license that permits this
  redistribution, and the required attribution, notice, or source-offer materials
  are recorded in this document.
- `OWNER_ACCEPTED` — the pinned upstream publishes the artifact without any license
  declaration.  The maintainer redistributes it under their own responsibility with
  full attribution, provenance record, and an explicit takedown contact; every such
  row must carry a matching `OWNER_ACCEPTED_NOTICE: <component-id>` record below.
  This status does not claim that a license grant exists.

Deleting a component row does not remove the associated licensing obligation.
A download being publicly accessible does not by itself grant redistribution rights.

```text
COMPONENT: zfturbo_adapted_source | bundle=python/src/core/vocal_separator.py | artifact=adapted-source | revision=e6279a79bcf861ea355ef7f8f76808a2731b6636 | license=MIT | status=VERIFIED
COMPONENT: yourmt3_checkpoints | bundle=models/yourmt3_all | artifact=5-checkpoint-set | revision=5e66c1ea173a8186e0d20432b841d3180cc015b5 | license=Apache-2.0 | status=VERIFIED
COMPONENT: yourmt3_patched_source | bundle=python/amt | artifact=inference-source-tree | revision=manifest:a51e21992e7b51502c4f6559d58c650008c40b78e3ace0378d3efbde894a228b | license=Apache-2.0-with-patches | status=VERIFIED
COMPONENT: leap_xe | bundle=models/audio-separator | artifact=checkpoint+config | revision=4e47d6662ae82eaa8b4ac4329fe66099a843b48e | license=UNDECLARED-upstream | status=OWNER_ACCEPTED
COMPONENT: polarformer | bundle=models/audio-separator | artifact=onnx+config | revision=9158719ee2173edd480a735764627526506fe4af | license=MIT | status=VERIFIED
COMPONENT: bs_roformer_sw_fixed | bundle=models/audio-separator | artifact=checkpoint+config | revision=370198fbb6997e3f5774778254698794e7b1267d | license=UNDECLARED-upstream | status=OWNER_ACCEPTED
COMPONENT: audio_separator | bundle=python/audio_separator | artifact=source+metadata | revision=0.44.1 | license=MIT | status=VERIFIED
COMPONENT: transkun_source | bundle=python/transkun | artifact=source+metadata | revision=2.0.1 | license=MIT | status=VERIFIED
COMPONENT: transkun_default_v2_weight | bundle=python/transkun/2.0.pt | artifact=checkpoint | revision=transkun:2.0.1 | license=MIT-package-bundled | status=VERIFIED
COMPONENT: transkun_v2_aug | bundle=models/transkun_v2_aug | artifact=checkpoint+config | revision=sha256:f61ebf6467d89081fde9728b659895a3e3d65b4c89516964178967167fae6590 | license=MIT-project-published | status=VERIFIED
COMPONENT: aria_amt_source | bundle=python/amt | artifact=source+metadata | revision=a1ab73fc901d1759ec3bc173c146b3c6a3040261 | license=Apache-2.0 | status=VERIFIED
COMPONENT: aria_amt_checkpoint | bundle=models/aria_amt | artifact=checkpoint | revision=8cc4cf5c83b47f2689ac256a947b2a57c17a4c8b | license=CC-BY-NC-SA-4.0 | status=VERIFIED
COMPONENT: bytedance_inference | bundle=python/piano_transcription_inference | artifact=source+metadata | revision=0.0.6 | license=MIT-classifier | status=VERIFIED
COMPONENT: bytedance_checkpoint | bundle=models/bytedance_piano | artifact=checkpoint | revision=doi:10.5281/zenodo.4034264 | license=CC-BY-4.0 | status=VERIFIED
COMPONENT: muscriptor_source | bundle=python/muscriptor | artifact=v0.3.0-beat-onset-musescore-source+metadata | revision=d73147e75e5b9b0c0a79ebe154587db4fd603e0c | license=MIT | status=VERIFIED
COMPONENT: beat_this_runtime_and_final0 | bundle=python/beat_this+models/beat_this | artifact=beat-this-1.1.0+final0.ckpt | revision=sha256:8c328b45f59d8dd3dff219253ff6a8d6482be57d0133a29140e2febbf8eb8331 | license=MIT | status=VERIFIED
COMPONENT: muscriptor_small_checkpoint | bundle=models/muscriptor_small | artifact=model.safetensors+config.json | revision=8c127f603b807520fa465c838e9bfee8a91ada4e | license=CC-BY-NC-4.0+model-specific-conditions | status=VERIFIED
COMPONENT: muscriptor_medium_checkpoint | bundle=models/muscriptor_medium | artifact=model.safetensors+config.json | revision=f32236969308476e01fd3aae67357de5feb05a2d | license=CC-BY-NC-4.0+model-specific-conditions | status=VERIFIED
COMPONENT: muscriptor_large_checkpoint | bundle=models/muscriptor_large | artifact=model.safetensors+config.json | revision=8809fdfbed2affa7ade94a7059e746e3880720e7 | license=CC-BY-NC-4.0+model-specific-conditions | status=VERIFIED
COMPONENT: musescore_general_soundfont | bundle=models/muscriptor_assets | artifact=MuseScore_General.sf2 | revision=7755beb2da7cb1d3c663ff4a9ad0d0e99437f78f | license=MIT | status=VERIFIED
COMPONENT: fluidsynth_runtime | bundle=system-runtime | artifact=system-package+runtime-libraries | revision=2.5.6-or-distribution-package | license=LGPL-2.1-or-later | status=VERIFIED
COMPONENT: pytorch_mps_runtime | bundle=python+native-runtime | artifact=torch:2.11.0+torchaudio:2.11.0+torchvision:0.26.0+MPS | revision=macos-arm64 | license=BSD-3-Clause | status=VERIFIED
COMPONENT: onnxruntime_cpu_sidecar | bundle=python/onnxruntime | artifact=source+native-runtime | revision=1.23.2 | license=MIT | status=VERIFIED
COMPONENT: pyqt6_runtime | bundle=python/PyQt6+Qt6 | artifact=source+native-runtime | revision=requirements-range | license=GPL-3.0 | status=VERIFIED
COMPONENT: ffmpeg_runtime | bundle=tools/ffmpeg | artifact=ffmpeg+ffprobe | revision=recorded-at-build | license=LGPL-or-GPL-per-build-audit | status=VERIFIED
```

OWNER_ACCEPTED_NOTICE: leap_xe
OWNER_ACCEPTED_NOTICE: bs_roformer_sw_fixed

## Verified declarations and owner-accepted artifacts

### MuScriptor public runtime, three gated checkpoints, and demo playback assets

- Runtime source: [muscriptor/muscriptor](https://github.com/muscriptor/muscriptor/tree/d73147e75e5b9b0c0a79ebe154587db4fd603e0c),
  pinned v0.3.0 commit `d73147e75e5b9b0c0a79ebe154587db4fd603e0c`, package version `0.3.0`,
  with seven runtime source files verified by SHA-256; declared source license: MIT.
- [Beat This](https://github.com/CPJKU/beat_this) `1.1.0` and the official
  `final0.ckpt` are the product's only beat/downbeat detector. The source and
  published model are MIT-licensed. The exact checkpoint is 81,058,141 bytes with
  SHA-256 `8c328b45f59d8dd3dff219253ff6a8d6482be57d0133a29140e2febbf8eb8331`;
  source installs prepare it before conversion.
  Inference uses `dbn=False` and no alternate detector or placeholder BPM.
- Models:
  [MuScriptor/muscriptor-small](https://huggingface.co/MuScriptor/muscriptor-small)
  at pinned revision `8c127f603b807520fa465c838e9bfee8a91ada4e`,
  [MuScriptor/muscriptor-medium](https://huggingface.co/MuScriptor/muscriptor-medium)
  at pinned revision `f32236969308476e01fd3aae67357de5feb05a2d`, and
  [MuScriptor/muscriptor-large](https://huggingface.co/MuScriptor/muscriptor-large)
  at pinned revision `8809fdfbed2affa7ade94a7059e746e3880720e7`.
  All three model repositories declare CC BY-NC 4.0, are gated, and publish the
  same additional conditions requiring users to hold all necessary rights for
  input recordings and generated transcriptions. Users must accept each model's
  terms and authenticate with Hugging Face before
  `download_muscriptor_model.py --size all` can retrieve the complete set.
- Download and use remain non-commercial under CC BY-NC 4.0, must retain
  attribution, and remain subject to the model pages' specific conditions. Users
  must have all rights required for every input recording and transcription.
- Playback SoundFont: `MuseScore_General.sf2` from
  [MuScriptor/assets](https://huggingface.co/MuScriptor/assets/tree/7755beb2da7cb1d3c663ff4a9ad0d0e99437f78f),
  pinned revision `7755beb2da7cb1d3c663ff4a9ad0d0e99437f78f`. The prepared model asset
  retains the exact MIT-licensed SF2 file and upstream acknowledgements.
  FluidR3 was created by Frank Wen (Copyright 2000-2002, 2008); the mono
  conversion is Copyright 2014-2016 Michael Cowgill; the MuseScore adaptation is
  Copyright 2018 S. Christian Collins; Temple Blocks were provided by Ethan Winer
  (Copyright 2002), and Drumline Percussion by Michael Schorsch (Copyright 2016).
  The upstream MIT grant permits use, copying, modification, publication,
  distribution, sublicensing, and sale provided the copyright and permission
  notices are retained. The work is supplied without warranty.
- Synthesizer: [FluidSynth 2.5.6](https://github.com/FluidSynth/fluidsynth/tree/v2.5.6),
  LGPL-2.1-or-later. The macOS source install uses the Homebrew system package.

### YourMT3+ source and five selectable checkpoints

- Upstream: [mimbres/YourMT3 Hugging Face Space](https://huggingface.co/spaces/mimbres/YourMT3)
- Pinned Space revision: `5e66c1ea173a8186e0d20432b841d3180cc015b5`
- Redistributed checkpoint material: the five identities listed by
  `OFFICIAL_YOURMT3_MODEL_KEYS`.
- Declared checkpoint/Space license: Apache License 2.0 (the pinned Space card
  declares `license: apache-2.0`).
- Patched-source provenance: the project ships a 40-file inference tree
  rooted at the pinned Space `amt/src` tree (project manifest
  `a51e21992e7b51502c4f6559d58c650008c40b78e3ace0378d3efbde894a228b`, identical on
  supported checkouts via POSIX-order hashing). The project applies a
  controlled compatibility patch set recorded in the repository history
  (`YourMT3/amt/src`); training, dataset preprocessing, experiments, and upstream
  development tests are intentionally excluded from this inference-only tree.
  The GitHub landing repository [mimbres/YourMT3](https://github.com/mimbres/YourMT3)
  carries GPL-3.0 on its own landing contents; the bundled `amt/src` tree ships from
  the Apache-2.0 declared HF Space pinned above.

### BS-RoFormer Leap XE 90-band vocals — OWNER_ACCEPTED

- Upstream: [pcunwa/BS-Roformer-Leap](https://huggingface.co/pcunwa/BS-Roformer-Leap/tree/4e47d6662ae82eaa8b4ac4329fe66099a843b48e)
- Pinned revision: `4e47d6662ae82eaa8b4ac4329fe66099a843b48e`
- Redistributed material: `bs_leap_xe_voc.ckpt` and its configuration.
- License status: **undeclared upstream** (the pinned model metadata has no license
  value and the pinned repository contains no license file, verified 2026-07-17).
- Distribution record: the maintainer redistributes this artifact with full
  attribution to the pinned upstream under their own responsibility, and will remove
  it on request of the rights holder via the project issue tracker.  No license
  grant is claimed by this record.

### BS PolarFormer accompaniment

- Upstream: [bgkb/bs_polarformer](https://huggingface.co/bgkb/bs_polarformer/tree/9158719ee2173edd480a735764627526506fe4af)
- Pinned revision: `9158719ee2173edd480a735764627526506fe4af`
- Redistributed material: the PolarFormer ONNX model and configuration used for the
  `VOCAL_SPLIT` accompaniment path.
- Declared license: MIT (the pinned model card declares `license: mit`).

### BS-RoFormer SW Fixed six-stem checkpoint — OWNER_ACCEPTED

- Upstream: [noblebarkrr/mvsepless_resources](https://huggingface.co/noblebarkrr/mvsepless_resources/tree/370198fbb6997e3f5774778254698794e7b1267d)
- Pinned revision: `370198fbb6997e3f5774778254698794e7b1267d`
- Redistributed material: `bs_6stem_fixed.ckpt` and
  `bs_6stem_fixed_config.yaml`.
- License status: **undeclared upstream** (the pinned repository metadata has no
  license value and no license file was found, verified 2026-07-17).
- Distribution record: the maintainer redistributes this artifact with full
  attribution to the pinned upstream under their own responsibility, and will remove
  it on request of the rights holder via the project issue tracker.  No license
  grant is claimed by this record.

### audio-separator 0.44.1

- Upstream: [karaokenerds/python-audio-separator](https://github.com/karaokenerds/python-audio-separator/tree/v0.44.1)
- Redistributed material: package code used to run the separation models.
- Declared license: MIT, in the upstream `LICENSE` file and PyPI metadata.

### TransKun default V2 and V2 Aug

- Upstream package/source: [TransKun 2.0.1](https://pypi.org/project/transkun/2.0.1/)
  / [Yujia-Yan/Skipping-The-Frame-Level](https://github.com/Yujia-Yan/Skipping-The-Frame-Level)
- Redistributed material: `transkun==2.0.1`, including its exact bundled default V2
  checkpoint (`2.0.pt`) and resources.
- Declared package/source-code license: MIT (PyPI classifier and upstream `LICENSE`).
- Default V2 checkpoint: the upstream publisher ships `2.0.pt` **inside** the
  MIT-licensed `transkun` package itself, as the package's built-in resource.  The
  maintainer records the position that the publisher's MIT grant covers the package
  as shipped, including its bundled checkpoint (`license=MIT-package-bundled`).
- Separate V2 Aug artifact: `checkpointTransformerAug.zip`, Google Drive file ID
  `1Hg5ua8vYdtg1Y-MnXD0mLyhRK9Srd7hm`.  The artifact is published by the upstream
  author from the official MIT-licensed repository's README "Model Cards" section
  ("For more checkpoints, e.g, those reported in the paper, see Model Cards"), as
  part of the same project (`license=MIT-project-published`).

### Aria-AMT source and checkpoint (CC BY-NC-SA 4.0 compliance)

- Source: [EleutherAI/aria-amt](https://github.com/EleutherAI/aria-amt/tree/a1ab73fc901d1759ec3bc173c146b3c6a3040261)
- Pinned source revision: `a1ab73fc901d1759ec3bc173c146b3c6a3040261`
- Source license: Apache License 2.0, from the pinned upstream `LICENSE`.
- Checkpoint source: [loubb/aria-midi](https://huggingface.co/datasets/loubb/aria-midi/tree/8cc4cf5c83b47f2689ac256a947b2a57c17a4c8b)
- Pinned checkpoint revision: `8cc4cf5c83b47f2689ac256a947b2a57c17a4c8b`.
- Declared checkpoint/dataset license: CC BY-NC-SA 4.0.
- Compliance record: the checkpoint remains **unmodified** and under CC BY-NC-SA
  4.0; it is not re-licensed and no other component is affected. Distribution, if
  performed, must be **non-commercial** and retain this attribution:
  "aria-midi" dataset by loubb, pinned revision above, license
  [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).  No
  additional restrictions are applied to the checkpoint beyond its own license.

### ByteDance pedal-aware piano backend

- Runtime package: [piano-transcription-inference 0.0.6](https://pypi.org/project/piano-transcription-inference/0.0.6/)
- Package license: MIT declared by the publisher through the PyPI classifier
  `License :: OSI Approved :: MIT License` (`license=MIT-classifier`); the MIT
  permission notice is preserved in the bundled package metadata.
- Checkpoint: [High-resolution Piano Transcription with Pedals by Regressing Onsets and Offsets Times](https://doi.org/10.5281/zenodo.4034264), creator Qiuqiang Kong.
- Declared checkpoint license: CC BY 4.0.  This notice retains the title, creator,
  DOI, license, and an indication that the artifact is unmodified except for
  packaging.

### Major runtime components

- [ONNX Runtime 1.23.2](https://pypi.org/project/onnxruntime/1.23.2/):
  MIT license in package metadata.
- PyTorch, torchaudio, and torchvision are fixed to `2.11.0`, `2.11.0`, and `0.26.0`
  on macOS arm64 (BSD-3-Clause family licenses) and use Apple Metal (MPS).
- FFmpeg/ffprobe come from the host platform package manager; their exact build
  configuration determines whether LGPL or GPL terms apply.
- PyQt6 bindings are GPL-3.0 (Riverbank, dual GPL/commercial); Qt libraries are
  LGPL-3.0. The project's own code remains MIT (GPL-compatible).

## Music-Source-Separation-Training

- Upstream: [ZFTurbo/Music-Source-Separation-Training](https://github.com/ZFTurbo/Music-Source-Separation-Training)
- Reference version: [`v1.0.20`](https://github.com/ZFTurbo/Music-Source-Separation-Training/tree/v1.0.20), Git object `e6279a79bcf861ea355ef7f8f76808a2731b6636`
- Adapted portions: the Leap XE overlap/batching/reconstruction flow and the BS-RoFormer STFT/mask/iSTFT forward behavior used by `src/core/vocal_separator.py`
- Reference files: [`utils/model_utils.py`](https://github.com/ZFTurbo/Music-Source-Separation-Training/blob/v1.0.20/utils/model_utils.py) and [`models/bs_roformer/bs_roformer.py`](https://github.com/ZFTurbo/Music-Source-Separation-Training/blob/v1.0.20/models/bs_roformer/bs_roformer.py)
- License: MIT

The upstream MIT license text follows.

```text
MIT License

Copyright (c) 2024 Roman Solovyev (ZFTurbo)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
