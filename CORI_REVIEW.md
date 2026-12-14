# CORI release review · 14 December 2026

**Draft #6. No activation.** The selected private candidate uses the exact ProBook pair. No public binary distribution is approved. This record supersedes the earlier pilot notes.

## Using files already on the device

The opt-in candidate accepts ?cori=local on the official HTTPS origin or loopback. This option is not installed on the live site. After an approved deployment, open Chat, choose **Choose CORI folder**, select only the dedicated piper-local directory and enable **Voice**. The browser may call the selection an upload. JOPEY reads the eight files locally and never posts the folder. Choose **Disconnect CORI** to stop and release it. No folder grant is saved across reloads. Without the flag the simplified homepage keeps its ordinary native speech. The HTTP asset pilot requires loopback and ?piperPilot=1. Never use real accounts or memories in a local pilot.

Chromium on a capable desktop is the target. Constrained and unidentified devices, mobile, CrOS, data saver, missing or faulty files and replies over 280 cleaned characters use local English browser speech in opt-in mode, or text if no local voice is available. A failed attempt can be retried on a later reply. Regular native speech outside opt-in retains the existing browser policy. Recognition and JOPEY's normal chat service are separate from synthesis.

## Model decision

Original Windows manifest SHA-256 including CRLF is 1b4823e800f9935ca86fb7c7412f2f0fb8824e8bc6eaf6e9d78900dd657a2653. The supplied original remains private and unchanged. tools/cori-lock.json is its parsed equivalent with LF. Both package versions, SRI, tarball hashes and six vendor files match tools/cori-legacy-lock.json. Only the following pair changed. The two locks contain full file hashes and sizes. The legacy lock is reference evidence only. Never mix configurations or fall back to another model.

| Evidence | Selected ProBook | Earlier pilot |
|---|---|---|
| [Upstream](https://huggingface.co/rhasspy/piper-voices) snapshot | [58a8b940](https://huggingface.co/rhasspy/piper-voices/tree/58a8b9408e89ae616f72cdef2df05ebce43aa58d/en/en_GB/cori/medium) | [v1.0.0](https://huggingface.co/rhasspy/piper-voices/tree/375a0fe641dea077c2a47b4e9a056d6da521eed3/en/en_GB/cori/medium) |
| Last weights commit | cf910fb59f1d79ab3b625a63993a108751c6c25d | 3001aba6a7e29fca16fd6174d4fac367951b7929 |
| Last config commit | 0ca208afc2a2ee102b1e961e72e0a7e4907be3d0 | 3001aba6a7e29fca16fd6174d4fac367951b7929 |
| Verified config Git blob | a47e8f7e69350ede18e714dd08c4c96d769b81cf | dba82adcb901f9cb8084dedd976a51ea5524f89a |
| Model bytes | 63,221,984 | 63,531,379 |
| Piper / eSpeak | 1.5.0 / en-gb-x-rp | 1.0.0 / en |
| Map entries / noise scale / noise W | 166 / 0.5 / 0.333 | 157 / 0.667 / 0.8 |

The downloaded weights matched the upstream LFS SHA-256 values. These snapshots establish byte identity, not the original download date. Both are 22,050 Hz single-speaker voices. The shipped speech data includes Received Pronunciation. The old wrapper returned separate IDs for vowel pairs. The new adapter consumes the phoneme sequence, merges all five configured pairs and maps IDs from the selected config. Checked against [Piper 1.5.0](https://pypi.org/project/piper-tts/1.5.0/) source archive SHA-256 6053a505a61bbc8fa16dc06498355ae202c3470d0571397afa54e2d106ef5259. This is an independent adapter. Full reference-engine equivalence and subjective sound quality remain unverified.

## Verification and recovery

* Prior Windows listening evidence applies to the original assets. The latest build ran in headless Chromium 133 on Linux. The real Voice button, built-in JOPEY welcome, Voice Off, Stop, interruption, repeats and a simulated server response through sendMessage passed. A memory marker was excluded. No live inference, sign-in or account inspection. Mobile, CrOS, low RAM, missing model and remote-only voice tests used instrumented native speech. Eleven bridge tests passed.
* The unmodified candidate HTML was served by request interception at a simulated HTTPS origin. A wrong folder and same-size tampering were rejected. Verified local playback and disconnect passed. The only requests after selection were three same-origin application modules. An opaque sandbox frame brokers a private port to a dedicated worker. Its CSP prohibits connections. Worker fetch and XHR negative controls passed. Worker storage and parent document isolation were checked. The trusted page verifies hashes before execution. The engine gets asset buffers and cleaned speech text, no auth or memory objects. Any text intentionally included in a spoken answer is necessarily processed locally. This is scoped browser evidence, not a system-wide capture.
* Reproduction from a clean test checkout with verified piper-local files and Playwright Chromium uses python tools/build_piper_synthetic_home.py, python test/cori_browser.py and python test/cori_folder.py. Do not stage the assets in Git. The old piper-local-backend-560.mjs is historical and unused by both active voice paths.
* Main b3982d409e58dec3df944cd8ebefc225ff634d03 and the live homepage matched Git blob 40116788e681a0585ed19bf4eb08e4d82c26f258. Reversing the final homepage patch restored SHA-256 e48fcda4656edf1cd05e6720786b50960b8c0f999b6023a939b992b2039a9870. After a future merge, revert the merge on a recovery branch with git revert -m 1 MERGE_SHA or git revert SHA for a squash. Review intervening changes and verify the restored homepage before publishing. No Worker action.
* Before activation, check the corrected sound on Windows, confirm the intended local-folder experience and obtain owner approval. Hosted delivery separately requires cleared licences, corresponding sources and deploy-time controls. No executable vendor files or model weights are in the PR.
