<img src="assets/header.svg" width="100%" alt="Priyanshu Bisht: finding signal in noisy data. An animated sonar waterfall with amber target boxes." />

Most of what I build is a detector of some kind: code that decides when a blip in sonar, audio, logs or a link is worth a human's attention. I'm a B.Tech student, and I work on these with teams. Each project below credits who built it with me.

## projects · trigger: signal > noise

Four team projects, one oscilloscope. Each channel opens its repo. Every detection lights up when the sweep reaches it, including one detection the model misses.

<img src="assets/scope-top.svg" width="100%" alt="Oscilloscope bezel. Trigger: signal greater than noise. Channels 1 to 4." /><br>
<a href="https://github.com/Harshcodes04/Debris-Detection"><img src="assets/scope-ch1-sonar.svg" width="100%" alt="CH1 sonar, Debris-Detection (team project): one target hit, one missed. Ghost-gear held-out split of 398 images: precision 0.416, recall 0.330, F1 0.368." /></a><br>
<a href="https://github.com/priyanshubisht2611-prog/echosense"><img src="assets/scope-ch2-acoustic.svg" width="100%" alt="CH2 acoustic, EchoSense (team project): an energy gate opens over a bird call and a 22-byte LoRa-style packet is built." /></a><br>
<a href="https://github.com/priyanshubisht2611-prog/Chaotic-coders_Tamper-Proof-Security-Log-Vault"><img src="assets/scope-ch3-ledger.svg" width="100%" alt="CH3 ledger, Sentinel Vault (team project): auth events in fixed windows, SHA-256 chained, each window hash anchored to a contract. A burst of failed logins raises the risk score." /></a><br>
<a href="https://github.com/priyanshubisht2611-prog/Chaotic--coders-Link-Pulse"><img src="assets/scope-ch4-url.svg" width="100%" alt="CH4 URL, LinkPulse (team project): a sample .example URL is scanned character by character and the risk gauge reads high. Reported 99.52% accuracy on a PhiUSIIL holdout." /></a>

| Ch | Project | What it finds, and how | The number | Source |
|---|---|---|---|---|
| 1 | **[Debris-Detection](https://github.com/Harshcodes04/Debris-Detection)**<br><sub>team: [Harshcodes04](https://github.com/Harshcodes04), [akshatdalakoti-stack](https://github.com/akshatdalakoti-stack), [tiwariprachi3007](https://github.com/tiwariprachi3007), [surajofficiall1020-max](https://github.com/surajofficiall1020-max), [nehamehta914-dotcom](https://github.com/nehamehta914-dotcom), me</sub> | Ghost gear, drums, tyres and wrecks in side-scan sonar, geo-referenced from XTF navigation | P 0.416 · R 0.330 · F1 0.368 on a held-out ghost-gear split (398 images) | [README L40–41](https://github.com/Harshcodes04/Debris-Detection/blob/b3cc315eccc99c21f13dd625aa1855e2187333be/README.md?plain=1#L40-L41) |
| 2 | **[EchoSense](https://github.com/priyanshubisht2611-prog/echosense)**<br><sub>team: Team Dugtrio</sub> | Bird calls in forest audio. An ESP32 records and energy-gates audio, and BirdNET species ID runs in the edge simulator | 22-byte LoRa-style packet format · 20 Kumaon species | [`simulator.py` L409–456](https://github.com/priyanshubisht2611-prog/echosense/blob/5e28c2d6d2ce7c5ad1290acb44ce8240bb8d6840/edge/simulator.py#L409-L456) |
| 3 | **[Sentinel Vault](https://github.com/priyanshubisht2611-prog/Chaotic-coders_Tamper-Proof-Security-Log-Vault)**<br><sub>team: [nikshitpokhariya](https://github.com/nikshitpokhariya), me</sub> | Edits to auth logs after the fact, plus rule-based user risk scoring | Fixed windows (30 s in current code), SHA-256 chained, each window hash anchored via `LogVault.sol` | [`hash_windows.py` L10](https://github.com/priyanshubisht2611-prog/Chaotic-coders_Tamper-Proof-Security-Log-Vault/blob/f8c7980730b72857be408e9a6455a3eb2c7dcaf4/backend/hash_windows.py#L10) · [`LogVault.sol` L19](https://github.com/priyanshubisht2611-prog/Chaotic-coders_Tamper-Proof-Security-Log-Vault/blob/f8c7980730b72857be408e9a6455a3eb2c7dcaf4/blockchain/contracts/LogVault.sol#L19) |
| 4 | **[LinkPulse](https://github.com/priyanshubisht2611-prog/Chaotic--coders-Link-Pulse)**<br><sub>team: [notevenmayank](https://github.com/notevenmayank), [sumitmehta5836](https://github.com/sumitmehta5836), [nikshitpokhariya](https://github.com/nikshitpokhariya), me</sub> | Phishing URLs, scored 0–100 by a 23-feature Random Forest (the `/scan` endpoint) | Reported 99.52% accuracy on a hostname-grouped PhiUSIIL holdout | [`evaluation_report.json` L3](https://github.com/priyanshubisht2611-prog/Chaotic--coders-Link-Pulse/blob/fb2904f7ff94ecbcdee26a3b09748af6d796d046/backend/ml/evaluation_report.json#L3) |

<sub>Every number comes from a named split, holdout or format, not from general real-world accuracy. Source links are pinned to an exact commit. CH1 is a candidate generator for human analysts, not a final decision.</sub>

## signal chain

| <img src="assets/icons/sense.svg" width="22" alt="" /><br>**Sense** | <img src="assets/icons/detect.svg" width="22" alt="" /><br>**Detect** | <img src="assets/icons/serve.svg" width="22" alt="" /><br>**Serve** | <img src="assets/icons/show.svg" width="22" alt="" /><br>**Show** | <img src="assets/icons/prove.svg" width="22" alt="" /><br>**Prove** |
|:---:|:---:|:---:|:---:|:---:|
| C++ · ESP32 | Python · PyTorch · YOLOv8 · OpenCV · scikit-learn · BirdNET | FastAPI · Flask · SQLite · Docker | React · TypeScript · Tailwind CSS · Leaflet | Solidity · Hardhat · SHA-256 hash chains |

## open questions

| Question | How I'd measure it |
|---|---|
| Does our URL-only phishing model still work on links reported *after* PhiUSIIL was collected? | Score newly reported phishing URLs and compare recall with the 99.52% holdout result |
| Can species ID move from our simulator onto the ESP32 itself? | On-device inference time and battery draw per detection, checked against the simulator's labels |
| How much does ghost-gear recall improve for every 100 frames labelled from the active-learning queue? | Recall on the same 398-image held-out split after each labelling round |

## send a signal

Do you have labelled side-scan sonar or Himalayan bird audio? I'd like to test against it. Reach me on [LinkedIn](https://www.linkedin.com/in/priyanshu-bisht-bh/) or by [email](mailto:priyanshubisht2611@gmail.com).

<sub>The scope strips are generated by <a href="scope/build.py"><code>scope/build.py</code></a> and the header by <a href="assets/make_header.py"><code>assets/make_header.py</code></a>. The icons are hand-drawn. When these files change, a read-only CI check rebuilds the generated images and lints every SVG.</sub>
