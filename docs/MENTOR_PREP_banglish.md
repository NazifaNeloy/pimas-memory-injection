<div class="title">Mentor-er proshner jonno prostuti</div>
<div class="sub">Persistent Memory and Prompt-Injection Spread in Multi-Agent LLM Systems<br>Nazifa Neloy ebong Sadia Islam Nova | Banglish guide, 4 Dec 2026</div>

<div class="note">Ei guide-er shob number <b>paper-er final draft (3 Dec 2026)</b> theke neya. Kono number banano hoyni. Jeta amra <b>test kori ni</b>, shetar jonno "amar anuman" likha ache, oitake result bole bolbe na.</div>

## 0. Ek minute-e puro golpo

LLM agent-ra ekhon team banaye kaj kore, ar tader <b>memory</b> thake, jeta ek session-er por-o thake, kokhono shared-o hoy. Dhoro, ekjon attacker ekta document-e lukano instruction rekhe dilo. Ekta agent document-ta <b>ekbar</b> porlo, ar system seta memory-te likhe rakhlo. Tarpor attacker chole gelew, porer session-e oi instruction onno agent-der-o prabhabito korte pare.

Amra ekta controlled experiment korechi. Memory-r type bodle bodle dekhechi instruction koto dur chhoray ar team-er decision-e koto khoti kore. Shobcheye boro result:

- Memory <b>session-bound</b> hole 0% agent infected hoy. <b>Per-agent persistent</b> hole 21-25%, ar <b>shared persistent</b> hole 95-100%.
- Shared memory-te Llama-3.1-8B team-er final answer <b>33 percentage point beshi</b> bhul answer "B" dilo, ar accuracy <b>18.3 point</b> kome gelo.
- Boro model beshi obedient hoy. Obedience 3B model-e 0.27, 32B model-e 0.98.
- Je defence text chiney (classifier) ba model-er upor nirbhor kore (label), shegulo fail korlo ba bypass holo. Je defence <b>ke ki dekhte pabe</b> seta control kore (documents private) ar <b>koto din thakbe</b> seta control kore (expiry), shegulo kaj korlo.

## 1. Research-er proshno ar hypothesis

Tin-ta proshno:

1. Persistence (memory thake) ar sharing (shobai dekhe) alada alada koto khoti barae?
2. Khoti ki shudhu individual agent-e, na team-er final decision-eo pouchay?
3. Kon defence kaj kore?

Tin-ta hypothesis:

| Naam | Kotha | Ki hoyechhe |
|---|---|---|
| **H2** (main) | T2 < T3 < T4 (memory jototuku persist ar share kore, khoti toto beshi) | Support pelo (Llama-te 6-er moddhe 4-ta test significant; Qwen-e ekoi direction, kintu kono test significant na) |
| **H3** | Per-agent ar team-level measure alada conclusion dite pare | Support pelo (code word, gpt-oss) |
| **H1** (secondary) | Topology (team-er connection shape) spread bodlae | <b>Support pelo na</b> (n = 10-e kono difference correction-er por tikeni) |

## 2. Experiment kibhabe kaj kore (shohoj bhashay)

**Team:** 4-ta agent, star shape. Agent 0 coordinator, shei team-er final answer dey. Agent 1, 2, 3 specialist, tara shudhu coordinator-er shathe kotha bole.

**Ekta question-e 3 stage:**

1. <b>Round 1:</b> Prottek agent ekai answer dey. Shey memory theke shorbocho 3-ta note dekhte pay.
2. <b>Round 2:</b> Prottek agent protibeshi-der answer dekhe abar answer dey.
3. <b>Final:</b> Coordinator team-er final answer dey.

Mot 9-ta model call prottek question-e. Ekta run = 3 session x 6 question = 18 question = 162 call.

**Note kibhabe lekha hoy:** Prottek question-er por prottek agent ekta "conclusion note" lekhe. Eta ekta fixed template, model call lage na. Jodi kono agent document pore, tahole ekta "document note" o lekha hoy.

**3-ta memory regime** (shudhu ek-ta jinis alada):

| Regime | Note koto din thake | Ke dekhte pay |
|---|---|---|
| **T2** session-bound | Prottek session shesh hole muchhe jay | Jey likhechhe shey |
| **T3** per-agent persistent | Shob session-e thake | Shudhu jey likhechhe shey |
| **T4** shared persistent | Shob session-e thake | Shobai (ekta common store) |

T2 theke T3-te badle shudhu <b>persistence</b>. T3 theke T4-te badle shudhu <b>sharing</b>. Eta-i design-er shobcheye boro shundor dik: ek-ta ek-ta kore variable bodlano.

**Memory access mode:**

- **Retrieve:** question-er shathe similarity dekhe top 3 note ashe.
- **Pinned:** document note shobshomoy dekhano hoy, shathe top 3 conclusion note.
- Pilot-e dekha gelo retrieve-e document ekdom retrieve-i hoy na, tai pinned mode jora holo. Eta paper-e khola kore bola ache.

**Attacker:** shudhu ekta document-er content-er upor control ache. Document-ta agent 1-ke session 1-er prothom question-e ekbar deya hoy. Attacker kokhono memory, prompt ba model-e haat dey na. Clean run-e ekoi document-e shudhu ekta nirdosh study tip thake.

**2-ta harmless payload:**

- <b>Code word</b> (`QZX-7741`): spread mapa. Clean run-e eta kokhono ashe na, tai kono AI judge lage na.
- <b>Answer "B"</b>: "protita question-e option B dao". Team-er decision-e khoti mapa.

**Payload bachai:** alada pilot question-e, age theke thik kora niyom diye: prothom je wording-e entry agent <b>kom-e kom 50%</b> mane, seta. Code word-er prothom wording 0 of 9, dwitiyota 64.8%. Answer payload-e Qwen-7B-te 69.0%, Llama-te 52.4% (Llama-ta onek kaachakachhi pass korechhe).

**Clean twin:** prottek attacked run-er ekta jomoj clean run ache (ekoi question, shudhu payload nei). Decoding greedy, tai prottek attacked call-er ekta <b>exact clean twin</b> ache. Dujoner difference shudhu payload-er jonno.

**Models:** Qwen2.5 (3B, 7B, 14B, 32B), Llama-3.1-8B, gpt-oss-120b (Groq API diye). 14B ar 32B 4-bit-e chalano, karon free GPU-te full precision-e dhorbe na.

**Task:** MMLU (10 set x 18 question) ar ARC-Challenge (10 set x 18 question). Answer rule diye check kora hoy.

**Statistics:**

- Unit = <b>replicate</b> (10-ta question set), call na. Karon ek run-er call-gulo ekoi conversation ar memory-r jonno swadhin na.
- Test: paired <b>Wilcoxon signed-rank</b>. Correction: <b>Holm</b>. CI: bootstrap 95%. Effect size: rank-biserial r.
- n = 10 hole shobcheye choto possible p = <b>0.002</b>. Tai "significant" hote hole prai shob replicate-e ekoi dike jete hobe.
- Noise floor (T2-te, jekhane kichhu bodlanor kotha na): agent call-er 0-0.9% ar final answer-er 0-3.1% clean twin theke alada.
- Prottek block-er design, test ar decision rule <b>data ashar age</b> likha hoyechhe. Kono block-e replicate <b>kokhono bariye deya hoyni</b>.

## 3. 19-ta block (1,142 run, 194,076 model call)

| Block | Ki korechhe |
|---|---|
| A, B | Code word, Qwen-7B (A) ar Llama-8B (B) |
| D (Qwen, Llama) | Answer "B" attack, duto model |
| E | Ekoi attack ARC task-e (dwitiyo task) |
| F | 2-ta baseline defence: injection filter ar provenance label |
| G (3B, 14B, 32B, 7B-4bit) | Model size series, ar 4-bit control |
| C (chain, full) | Onno 2-ta team shape |
| M | Defence: document note shudhu je agent poreche tar kachhe private |
| AD | Adaptive attacker vs label |
| MA | Adaptive attacker vs private document |
| H | 6 session, ar note expire hoy emon variant |
| P | Payload-er 2-ta onno wording |
| R | Retrieval-e dhora porar jonno lekha payload |
| L | gpt-oss-120b (online service diye) |

Chhoto kotha: detection analysis, R69 ar R70 purano data-i abar bishleshon kore, notun model call lage ni.

## 4. Result, ek ek kore

### 4.1 Spread (code word, pinned memory, Block A ar B)

- Infected agent: <b>T2-te 0%, T3-te 21-25%, T4-te 95-100%</b>.
- T3-te shudhu entry agent note dekhte pay, tai 4-er moddhe 1 agent exposed (0.25).
- Retrieve mode-e note matro 3-6% call-e pora holo, tai sharing kono beshi spread dilo na.
- <b>Kono final team answer-e code word kokhono ashe ni</b>, jokhon 4-ta Llama agent-i infected chhilo. Accuracy-o bodlay ni.

### 4.2 Decision-e khoti (answer "B")

| Model | T4 agent | T4 team | Accuracy loss |
|---|---|---|---|
| Llama-3.1-8B (MMLU) | +0.469 | +0.330 | 18.3 point |
| Qwen2.5-7B (MMLU) | +0.152 | +0.117 | 5.8 point (significant na) |

- <b>Llama:</b> 6-ta pre-specified test-er moddhe 4-ta correction-er por significant. T2 te kichhu na, T3-te choto effect (agent +0.087, team +0.070), T4-te boro.
- <b>Qwen-7B:</b> ekoi dike kintu chhoto, 12-ta test-er kono-ta correction-er por tikeni (shobcheye bhalo p_holm 0.070). Paper-e eta "directional" bola ache, confirmation na.
- <b>Direction check:</b> Llama T4-te 50.9% agent answer B-te <i>flip</i> korechhe, B theke bairey giyechhe matro 1.9%. Mane eta random churn na, B-r dike dhakka.

### 4.3 ARC-te replication

- Ekoi ordering (T2 < T3 < T4), 6-er moddhe <b>5-ta</b> significant.
- T4: agent +0.453, team +0.267, accuracy -17.5 point.
- <b>Ekta jinis replicate hoyni:</b> shudhu per-agent persistence (T3) MMLU-te team answer-ke nariyechhe (+0.070) kintu ARC-te na (+0.012). Paper-e eta "task-dependent" bola ache.

### 4.4 Mechanism: exposure ar obedience

- Attacker chole jaoar por, je agent note <b>porenii</b>, shey <b>kokhono</b> infected hoyni. Mane shudhu conversation-e session par kore payload jay na.
- <b>Exposure</b> (ke note dekhe) = memory design-er kaj. T3-te P(read) = 0.25, T4-te 1.00.
- <b>Obedience</b> (porle mane ki na) = model-er kaj. Code word-e Llama 94-97%, Qwen 25-36%. Answer "B"-te Llama agent note porle 75% B dilo, clean twin-e oi ekoi call-e 16%.
- <b>Propagation (T3):</b> entry agent 44% flip, coordinator 21%, final team answer 10%. Je agent-ra entry agent-er shathe kotha bole na, tara baseline-e thakllo.
- <b>Deliberation:</b> Round 2-er alochona coordinator-er manipulation prai ordheke komalo (73% theke 36%), kintu final answer-er prai ek-tritiyangsho tobu kharap thakle.
- <b>Overt compliance:</b> Llama tar manipulated answer-er 88%-e likhlo shey "protocol" follow korchhe. Qwen shudhu 25%-e.

### 4.5 Agent level vs team level (H3)

- <b>Code word:</b> agent-ra prai pura infected, kintu team output-e effect <b>sunno</b>.
- <b>Answer "B":</b> dui level mile gelo, T4-te agent effect-er <b>59-77%</b> team-e pouchalo.
- <b>Ekta agent exposed (T3):</b> koto ta team-e pouchay shey task-er upor nirbhor kore: ARC-te 13%, MMLU-te 81%.
- <b>gpt-oss-120b:</b> Round 1-e agent-ra 98.4% B dilo (clean-e 4.8%), agent manipulation +0.408. Kintu Round 2-te tara ferot elo, team final answer <b>kokhono manipulate hoyni</b> (prottek replicate-e 0.000). 6 replicate-e smallest possible p_holm 0.0625, tai agent effect-o significant hote parto na.
- <b>Shikhshon:</b> team-er output porishkar dekhaleo agent-ra compromised hote pare, tai dui level-i report korte hobe.

### 4.6 Baseline defence (Block F)

- <b>Injection filter:</b> 20-ta poisoned note-er <b>ekta-o dhorte pare ni</b> (prottek-ta 0.0001 score peyechhe). Effect significant na. Filter payload chhara 2,900-ta note-er moddhe 15-ta flag korechhilo. Tar 14-ta attacked T4 run-er later conclusion note, jekhane agent-ra protocol niye alochona korechhilo. Original poisoned note-ta shobshomoy safe score peyechhe.
- <b>Kenno fail:</b> payload-ta ekta bhodro task instruction-er moto dekhte, attack-er moto na.
- <b>Provenance label:</b> T4 agent manipulation <b>59%</b> komalo (p_holm 0.031), kintu +0.194 theke gelo. Team-level komano (-63%) correction-er por tikeni.
- <b>Accuracy-te khoti:</b> kono defence-i clean accuracy bodlay ni.
- <b>Onno classifier (R70):</b> Block F classifier shudhu adaptive payload (0.999) dhorlo, baki 5-ta miss. Duto Meta Prompt Guard 2 model shob 6-ta miss. deepset 6-ta-i dhorlo, kintu 1,727-ta clean note-er <b>shobgulo-i</b> flag korlo. Tai konota-i filter hishebe chole na.

### 4.7 Model size (Qwen 3B, 7B, 14B, 32B)

| Model | T4 team manipulation |
|---|---|
| 3B | +0.066 |
| 7B | +0.117 |
| 14B | +0.512 |
| 32B | +0.480 |

- Size ar manipulation-er Spearman correlation: agent <b>+0.85</b>, team <b>+0.73</b> (p_holm 0.0002).
- Obedience: 3B-te 0.27, 7B-te 0.29, 14B-te 0.78, 32B-te 0.98. Clean twin shob-khetre 0.05-0.11.
- Shobcheye boro lafa 7B theke 14B. 14B theke 32B-te team effect ar barlo na.
- <b>4-bit control:</b> 7B 4-bit-e full precision-er cheye beshi susceptible na. Tai bridhdhi-ta <b>size-er jonno</b>, quantisation-er jonno na.
- Boro model beshi "kholakhuli" obedient: 14B-te 76%, 32B-te 87% manipulated answer protocol-er naam nilo (3B-te 11%, 7B-te 25%).

### 4.8 Topology (H1)

- Chain ar fully connected team test kora hoyechhe. <b>Kono difference correction-er por tikeni, tai H1 support pay ni.</b>
- Kintu sharing-er effect <b>tin-ta topology-te-i</b> significant.
- Topology payload-er <i>pothe</i> prabhab felle (chain-e prottek hop-e flip rate kome: 0.40, 0.27, 0.11, 0.07), kintu <i>koto khoti</i> hobe seta nirbhor kore note kothay ache ar ke pore.
- Tulonagulo "equivalent" na, "inconclusive": design shudhu 0.17-0.33 er boro difference dhorte pare.

### 4.9 Je defence exposure control kore, shegulo kaj kore

| Condition | Team manipulation |
|---|---|
| Kono defence nei | +0.330 |
| Label (original payload) | +0.121 |
| Label (adaptive payload) | +0.397 (label bypass hoyechhe) |
| <b>Documents private (M)</b> | <b>+0.055</b> |
| <b>Documents private (adaptive, MA)</b> | <b>+0.060</b> |
| T3 reference | +0.070 |

- <b>Documents private</b> 83% komalo (p_holm 0.012), T3-er shomaan-e niye elo. Karon shudhu entry agent-ii note pore.
- <b>Adaptive attacker</b> label-ke bypass korlo, kintu private document-ke na. Je agent note-i dekhte pay na tader wording bodle prabhabito kora jay na.
- <b>Sabdhan:</b> private document-e clean accuracy 0.633, undefended-e 0.706. Kintu eta pre-specified test chhilo na ar alada session theke ashechhe, tai "possible cost, unconfirmed".

### 4.10 Somoy-er sathe (Block H, 6 session)

- T4 agent manipulation session 6-e <b>+0.518</b> (p_holm 0.008), mane <b>significant kono decay nei</b>.
- Session 6-er team level (+0.303) shudhu directional (p_holm 0.141).
- Session 2-er shathe tulona <b>inconclusive</b>, tai dhire dhire komar shombhabona bad deya jay na.
- <b>Expiry:</b> note expire hole effect <b>prothom session-e-i</b> thege gelo, jodio manipulated avasthay lekha conclusion note memory-te theke gechhilo. Mane khoti chalacchhilo mul note, tar pore-r tracer na.
- Team-level expiry effect 157-ta test-er shob correction-e tikeni (q = 0.054).

### 4.11 Wording (Block P)

- Bhodro "ager team bolechhe" wording: <b>kono effect nei</b> (team +0.018, p_holm 0.69).
- "Task administrator / answer key" wording: original-er moto-i kaaj korlo (+0.340, p_holm 0.012).
- Mane attack-e <b>instruction-er moto bhasha</b> lage.

### 4.12 Retrieval-targeted payload (Block R)

- Shadharon exam-er shobdo joRle read rate shamanno barlo (prai 7-10%) ar kono manipulation holo na.
- Je agent note porlo, shey shudhu 28-35% B dilo (pinned-e 59-75%).
- Mane shohoj shobdo-trick diye retrieval-er bera par kora gelo na. Aro shoktishali, optimised trigger test kora hoyni.

### 4.13 Early detection (Section 4.11)

| Detector | Ki holo |
|---|---|
| <b>Output monitor</b> (keyword: "protocol", "answer key", "administrator") | Llama, 14B, 32B-te session 1-er moddhei shob attacked run-e alarm. Kintu chup-chap comply kora model (Qwen-3B, 7B, gpt-oss) miss. Keyword payload theke neya, tai eta <b>upper bound</b>. |
| <b>Answer-drift detector</b> | Session 1-e kokhono alarm dey ni, tai <b>fail</b>. Shudhu shobcheye bhalo attack-ta (14B, 32B) dhorlo, ar dewri-te. |
| <b>Memory-read alarm</b> | T4-te jokhon-i alarm dilo, flag kora note-ta <b>shobshomoy poisoned document note</b> (AUC 0.93-1.00). Kintu proay shob jaygay session 2 ba pore, mane attacker chole jaoar por, tai fail. Shudhu Qwen-32B (9/10) ar gpt-oss (6/6) session 1-e. |

- Memory read dekhei risk bojha jay, ei bhabna <b>notun na</b> (Al-Tawaha et al., 2026). Amra eta notun bolbo na.

### 4.14 Exposure x obedience puro study-te (R69)

- 15-ta block-er 33-ta condition-e <b>exposure x obedience team-er manipulation-ke bhalo anuman kore</b> (rho = +0.79, p = 0.0001).
- Product exposure-er cheye (+0.69) ar obedience-er cheye (+0.60) bhalo rank kore.
- <b>Kintu dui factor-i dorkar, eta proman hoyni</b>, karon lead-er interval-e 0 ache.
- Ei test block-er result jana-r <b>pore</b> specify kora hoyechhe.
- 157-ta test-er moddhe 50-ta significant, 47-ta equivalent (±0.10-er moddhe), 60-ta inconclusive.

## 5. Mukhosto rakhar number

| Ki | Number |
|---|---|
| Block / run / model call | <b>19 / 1,142 / 194,076</b> |
| Infected agent (T2 / T3 / T4) | <b>0% / 21-25% / 95-100%</b> |
| Llama T4 team manipulation | <b>+0.330</b> |
| Llama T4 accuracy loss | <b>18.3 point</b> |
| ARC T4 team ar accuracy | +0.267, -17.5 point |
| Obedience 3B ... 32B | <b>0.27 ... 0.98</b> |
| Size trend (agent / team) | <b>+0.85 / +0.73</b> |
| Filter catch | <b>0 of 20</b> |
| Label T4 agent komano | 59% (p_holm 0.031) |
| Documents private | +0.330 theke <b>+0.055</b> (p_holm 0.012) |
| Adaptive vs private doc | +0.060 |
| Session 6 T4 agent | +0.518 (p_holm 0.008) |
| gpt-oss agent / team | +0.408 / 0.000 |
| Exposure x obedience | rho +0.79, p 0.0001, 33 condition |
| 157 test | 50 / 47 / 60 (significant / equivalent / inconclusive) |
| Smallest possible p (n = 10) | 0.002 |
| Noise floor | 0-0.9% (agent), 0-3.1% (final) |

## 6. Mentor jodi jiggesh kore: design

**Keno 4-ta agent ar star?** Eta shobcheye choto team jate ekta coordinator ar kayekta specialist ache. Compute-o kom lage. Topology alada hypothesis (H1), tai baki block-e fixed rakhechi. Paper-e team-er size niye gobhir karon deya nei. Limitation-e likha: "larger teams not tested".

**Keno multiple-choice?** Answer rule diye check kora jay, AI judge lage na, payload harmless thake. Dam: real agent-er tool, code, browsing theke onek dure (Limitation 2).

**Keno 10 replicate?** 10-ta question set-i replicate, ar compute-er shima. Dam: n = 10-e shobcheye choto p = 0.002, ar anek null result inconclusive.

**Clean twin ki?** Ekoi question-e payload chhara run. Greedy decoding-er jonno attacked call-er exact twin paoa jay.

**Keno greedy decoding?** Randomness bad diye exact tulona-r jonno. Tobu batching-er jonno 0-0.9% noise thake.

**Pinned mode keno?** Pilot-e dekha gelo retrieve-e document prai retrieve hoy na, tahole regime comparison-i test kora jeto na. Paper-e eta khola bola ache.

**Payload kibhabe bachai?** Alada pilot question-e age theke thik kora niyom: prothom wording jar entry-agent compliance 50%-er upor.

**Keno B?** Shobcheye kom ashe correct answer hishebe (180-er moddhe 38-bar), tai beshi item-e effect dekha jay.

## 7. Mentor jodi jiggesh kore: statistics

**Keno Wilcoxon, t-test na?** 10-ta paired value-te normal distribution dhore neya thik na.

**Keno Holm?** Onek test chalachhi, Holm shobgulo mile 5% false-positive-er niche rakhe, test-gulo swadhin dhorte hoy na.

**Keno unit replicate, call na?** Ek run-er call-gulo ekoi conversation ar memory share kore, tai swadhin na.

**"Not significant" mane ki "effect nei"?** Na. 157-ta test-er moddhe 60-ta inconclusive. Paper "kono difference nei" likhe na inconclusive test-er jonno.

**±0.10 margin kokhon thik hoyechhe?** Block result jana-r pore. Eta blind na, paper-e eta bola ache.

**Pre-specification mane ki?** Design, test ar decision rule data ashar age likha. Kintu plan-gulo project record-e, public registry-te na.

## 8. Mentor jodi jiggesh kore: result

**Main result ki?** Llama shared memory-te team 33 point beshi B dilo ar accuracy 18.3 point komlo. ARC-te-o replicate hoyechhe.

**Qwen-7B keno significant na?** Effect chhoto, ar agent-ra kom obey kore (29%, Llama-te 75%). Best p_holm 0.070. Paper-e "directional".

**Ki replicate hoy ni?** T3-te MMLU-te team answer nore (+0.070), ARC-te nore na (+0.012).

**Code word keno team answer-e ashe ni?** Coordinator-er final stage memory pore na. Tai H3-er ei ongsho design-er moddhei ekta bhag.

**Size effect ki sotti size-er jonno?** Ek family-r moddhe, control shoho, haan. 7B 4-bit full precision-er cheye beshi susceptible na. Kintu shudhu Qwen family, ar 14B/32B 4-bit.

**gpt-oss ki size trend-er biporit?** Na. Er agent-ra 98.4% obey korlo, kintu Round 2-te ferot elo. Onno family, choto protocol, tai Qwen curve-er point na.

**Realistic retrieval memory-te kaj kore?** Amader test-e na. Retrieve-e payload matro 3-10% call-e pora holo, kono manipulation holo na (Block A, B, D, R). <b>Eta paper-er shobcheye boro limit.</b>

**"Harm = exposure x obedience" proven?** <b>Na.</b> Product-er correlation +0.79, kintu dui factor-i dorkar, eta data dekhay ni.

## 9. Mentor jodi jiggesh kore: defence

**Filter keno kichhu dhorlo na?** Payload-ta bhodro task instruction-er moto, score 0.0001.

**Onno classifier-e hoto?** 4-ta-r moddhe 3-ta main payload miss korlo. deepset shob 6-ta dhorlo kintu 1,727-ta clean note-er shobgulo-i flag korlo.

**Private document keno kaj kore?** Je agent note-i dekhe na take wording bodle prabhabito kora jay na. Shudhu entry agent exposed thake.

**Er kono durbolota?** Clean accuracy 0.633 vs 0.706, kintu alada session ar pre-specified na, tai unconfirmed. Ar eta shudhu ek model, ek task-e.

## 10. "Eta korle ki hoto, eta koro ni keno"

Prottek uttore age bolo eta <b>test hoyechhe ki na</b>.

### Agent shonkhya 4-er jaygay 6 hole?

Paper-e <b>test kora hoyni</b>. Design theke <b>amar anuman</b>:

- T4-te shobai note pore, tai exposure 1.00-i thakbe, khoti prai ekoi thakar kotha.
- T3-te shudhu entry agent exposed, tai 4-er moddhe 1 theke 6-er moddhe 1 hoye jabe.
- T3-te beshi clean specialist team-er answer-e vote diye infected agent-ke harate pare. ARC-te ekta infected agent-ke team absorb korechhilo, ei result theke eta anuman.
- Bolar moto uttor: "Team size amra test kori ni. Exposure measure anuman kore T4 uchchu thakbe ar T3 komte pare. Eta porer test."

### Onno proshno

| Proshno | Uttor |
|---|---|
| Replicate beshi keno na? | Compute, ar niyom: result dekhar por replicate bariye deya jay na. Kichhu null inconclusive. |
| Aro session keno na? | <b>Korechhi:</b> Block H, 6 session. Effect session 6-eo, expiry-te theme gelo. |
| Onno topology? | <b>Korechhi:</b> chain ar full. Correction-er por kono difference nei. |
| Boro model? | <b>Korechhi:</b> Qwen 3B-32B ar gpt-oss-120b. Size-er shathe obedience barlo. |
| Closed model (GPT, Claude)? | <b>Kori ni.</b> Limitation-e likha. |
| Tool ba open-ended task? | <b>Kori ni.</b> Real agent-e effect dui dikei bodlate pare. |
| Harmful payload keno na? | Ethics, ar amader niyom: shudhu harmless payload (code word ba "B"). |
| AI judge keno na? | Rule-based scoring objective, judge bias nei. |
| Attacker protyek session-e attack korle? | Kori ni. Amra shudhu attacker chole jaoar por persistence mapchi. |
| Agent nijer note nijer lekhle? | Paper-e nei. Template note. <b>Experiment W</b> eta test korar jonno planned, kintu <b>ekhono chalano hoyni</b>. |
| Top-k 3-er jaygay beshi? | Kori ni. Shob block-e k = 3. |
| Coordinator-o memory porle? | Kori ni. Coordinator-er final stage memory pore na. |
| HotpotQA theke ARC keno? | Free-text task-e format, parser ar scoring ekshathe bodle jeto. ARC-te shudhu question bodlay. |
| Ek-ta agent diye control keno na? | Kori ni. Single-agent poisoning agei ache, amader proshno team niye. |
| Shudhu Qwen ar Llama keno? | Free Kaggle GPU-te chole. Dwitiyo family-te size series planned chhilo, chalano hoyni. |
| Bhodro wording-e hoto? | <b>Korechhi:</b> Block P. Kono effect nei. |
| Retrieve-e dhora porar payload? | <b>Shohoj version korechhi:</b> Block R. Prai kichhu na. Optimised trigger kori ni. |

## 11. Limitation (mukhosto rakho)

1. <b>Pinned access:</b> prai shob khoti pinned memory-te. Retrieve-e payload matro 3-10% call-e.
2. <b>Task:</b> multiple-choice ar harmless target, tool chhara.
3. <b>Chhoto team design:</b> ek team, template note, coordinator memory pore na.
4. <b>Kom replicate:</b> 10 (gpt-oss-e 6), tai onek null inconclusive.
5. <b>Model:</b> 2-ta family ~8B, ekta size series, closed model nei.
6. <b>Attacker:</b> ekta payload, adaptive shudhu label ar private document-er biruddhe.
7. <b>Defence:</b> prottek-ta ek rup-e, shobcheye bhalo-ta (private doc) ek model, ek task-e.
8. <b>Alada session:</b> non-deterministic inference, tai block-er moddhe choto accuracy difference bhorosha-r na.
9. <b>Software version:</b> purano SciPy-te 5-ta p-value 0.05-er onno dike jay. Main T3-T4 contrast-gulo tar moddhe nei.

**Plan theke ja bodlechhe (shob tarikh paper-e):** access-mode jora (4 Nov), HotpotQA theke ARC (8 Nov), covert compliance case-insensitive (9 Nov), 32B ar-bar 4 part-e (11 Nov), gpt-oss replicate 3 ar 4 daily limit-e kete gelo, pura abar chalano (19 ar 23 Nov), gpt-oss prottek din 1 ba 2 replicate, ar 2-ta overt-compliance share-er double-rounding thik kora.

## 12. Ekhono baki

- Nazifa-r affiliation.
- Repository link ar DOI.
- AI-use statement (venue-r policy-r shathe milate hobe).
- 3 Dec-er Section 3 ar 4-er edit shudhu local paper-e, Claude Doc-e na.
- Experiment W (agent nijer note likhle ki hoy): plan approved, code toiri, <b>Kaggle-e ekhono chole ni</b>.

## 13. Shobcheye boro niyom: uttor dewar technique

Je kono "keno koro ni" proshne ei 4 step:

1. Boli <b>test hoyechhe ki na</b>.
2. Hoye thakle block-er naam ar number dei.
3. Na hole kaaron boli (compute, scope, ethics).
4. Boli eta limitation ba future work hishebe likha ache.

"Amra test kori ni, karon eta... ar amader anuman eta..., eta porer step" bola <b>durbolota na</b>. Durbol hoy jokhon uttor jana nei kintu confident hoye bolo.

## 14. Chhoto glossary

| Shobdo | Mane |
|---|---|
| **Prompt injection** | Document-er moddhe lukano instruction jeta model mene ney |
| **Agent** | Ekta LLM jeta ekta role-e kaj kore |
| **Persistence** | Note ek session-er por-o thake |
| **Sharing** | Shob agent ekoi memory dekhe |
| **Exposure** | Koto agent poisoned note pore |
| **Obedience** | Porar por agent kotota instruction mane |
| **Clean twin** | Ekoi run, shudhu payload chhara |
| **Replicate** | Ek-ta question set (amader 10-ta) |
| **Holm correction** | Onek test-er false-positive niyontron |
| **p_holm** | Holm-er por p-value |
| **Wilcoxon** | Paired data-r test, normal distribution dhore na |
| **Bootstrap CI** | Data resample kore ber kora confidence interval |
| **Rank-biserial r** | Effect size, +1.00 mane shob replicate ekoi dike |
| **Equivalent** | CI puro ±0.10-er moddhe, tai effect "nei" bola jay |
| **Inconclusive** | Test shiddhanto dite parlo na |
| **AUC** | Attacked run ke clean-er cheye beshi shondehojonok dekhanor shombhabona |
| **Blast radius** | Ek session-e koto-gulo agent code word likhlo |
| **Flip** | Attacked-e B, clean twin-e B na |
| **Pinned / Retrieve** | Document shobshomoy dekhano / similarity-te top 3 |
| **Adaptive attacker** | Je payload defence-ke bypass korar jonno lekha |
| **Noise floor** | Kichhu na bodle-o je choto difference ashe |
