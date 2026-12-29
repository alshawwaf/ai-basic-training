# Inside the AI Factory

An AI factory is a data centre whose product is tokens. This lesson follows one question from the power plant to the answer. At the end you can say where the money, the power and the time go, and why an agent uses so many tokens.

> **Stage:** 6  |  **Lesson:** 6.2  |  **Time:** 60 min  |  **Format:** Interactive lesson

---

## Overview

In lesson 6.1 a language model was a machine: tokens go in, one pass gives a score for each possible word, one word is picked, and the loop repeats. This lesson looks at the building around that machine.

Many figures here are prices, estimates and market numbers from 2025 and 2026. Each one names its source and date. Check them again before you quote them to a customer.

---

## Step 1: Why answers need racks

**Search retrieves, AI generates.** A search engine read and indexed the pages long before you asked. Your question is one lookup, and the next person gets the same pages almost for free. A language model has nothing ready. It runs once for every token it writes, and the next person who asks gets a new run.

For a short question the energy is now close to a classic search. Google gives 0.24 watt-hours for its median Gemini text prompt. The old saying "ten times a search" comes from an estimate of 2.9 watt-hours from early 2024. The difference grows with the length of the work.

**Four machines carried the growth of the models:**

| Machine                             | Carried AI until |
|:------------------------------------|:-----------------|
| CPU, the general processor          | about 2012       |
| One GPU                             | about 2018       |
| A server with eight GPUs            | about 2022       |
| A rack with 72 GPUs that act as one | today            |

**Three reasons fill the rack today:**

- **Growth.** The compute that trains frontier models, the largest models of their time, grows 4 to 5 times a year.
- **Reasoning.** The model writes a long chain of thinking before the answer. NVIDIA says a hard question can need over 100 times the compute of one pass.
- **Long context.** Agents send longer and longer conversations, and the memory that holds them grows with every token.

Not every model needs a rack. An open model with about 100 billion parameters fits on one GPU.

---

## Step 2: The factory in ten floors

Read the building from the basement up. Electricity comes in at the bottom, tokens leave at the top.

| Floor | Name       | What it does                                          | Share of the bill for one gigawatt    |
|:------|:-----------|:------------------------------------------------------|:--------------------------------------|
| 10    | User       | Sends a question, gets tokens                         | not part of the bill                  |
| 9     | Model      | Writes the reply                                      | not listed                            |
| 8     | Software   | Queues, batches and schedules the work                | not listed                            |
| 7     | Networking | Fibre and switches that keep thousands of chips in step | 13%                                 |
| 6     | Storage    | Model weights and data when nobody is using them      | 1 to 1.5%                             |
| 5     | Servers    | Racks of GPUs that do the arithmetic                  | 42% (GPUs 39% and CPUs 3%)            |
| 4     | Cooling    | Carries almost every watt out again as heat           | 4%                                    |
| 3     | Building   | The shell, the physical security, the floor space     | no figure                             |
| 2     | Delivery   | Substations and switchgear step the voltage down      | about a third, the line "power gear"  |
| 1     | Generation | Power plants, turbines and reactors                   | not listed                            |

The shares are Bernstein's estimate from November 2025. How the lines of the bill are placed on the floors is our reading.

---

## Step 3: The bill and the power

### What a gigawatt buys

One gigawatt running all year is the electricity of about 840,000 average American homes (our arithmetic: 8.76 billion kilowatt-hours a year divided by about 10,400 for each home). Bernstein estimated the bill for one gigawatt of AI capacity at about 35 billion dollars in November 2025, for racks of the GB200 generation.

| Line       | Share         | Dollars (our arithmetic) | Detail                                                               |
|:-----------|:--------------|:------------------------------------|:---------------------------------------------------------------------|
| GPUs       | 39%           | 13.7 billion                        | NVIDIA's gross profit alone is about 29% of the whole bill           |
| Power gear | about a third | 11.7 billion                        | Generators 6%, transformers 5%, UPS 4%, and switchgear               |
| Networking | 13%           | 4.6 billion                         | Switches, DPUs, network cards, copper                                |
| Cooling    | 4%            | 1.4 billion                         | Air and liquid                                                       |
| CPUs       | 3%            | 1.1 billion                         | The host processors                                                  |

Newer estimates change the total, not the shape: Bernstein 34.6 to 39.5 billion dollars (October 2026), Morgan Stanley about 49 billion for a Vera Rubin site (November 2026), NVIDIA about 60 billion (August 2026).

### Who pays

| Buyer     | Expected capital spending 2026   |
|:----------|:---------------------------------|
| Amazon    | about 220 billion dollars        |
| Alphabet  | 195 to 205 billion dollars       |
| Microsoft | about 170 billion dollars        |
| Meta      | 135 to 145 billion dollars       |

Together this is about 730 billion dollars, about 75% more than the 416 billion of 2025. The total is our sum of the guidance of each company. Microsoft's fiscal year ends in June, so the periods do not match exactly.

### Power in one cabinet

| Rack             | Power           | Whose figure                       | Old racks with the same power |
|:-----------------|:----------------|:-----------------------------------|:------------------------------|
| Traditional rack | 5 to 10 kW      | Data Center Knowledge              | 1                             |
| GB200 NVL72      | about 120 kW    | NVIDIA                             | 12 to 24                      |
| GB300 NVL72      | up to 142 kW    | NVIDIA                             | 14.2 to 28.4                  |
| Vera Rubin NVL72 | 180 to 220 kW   | estimate by SemiAnalysis           | 18 to 44                      |

The last column is our division: the lower end by 10 kW, the upper end by 5 kW.

### The wait for the grid

Chips arrive in months. A grid connection takes years. Before about 2022 a large load was connected in 12 to 18 months. A 100-megawatt connection now takes about 4 years on average in the United States and about 7 in Northern Virginia. Large transformers take 2 to 4 years to arrive. The two figures for today's grid are JLL's.

Buyers go around the queue in three ways:

- **Restart a reactor.** Crane, the former Three Mile Island Unit 1, gives 835 megawatts to Microsoft for 20 years, from the second half of 2027.
- **Sign for nuclear power.** Meta: up to 6.6 gigawatts by 2035. Amazon with Talen: 1.92 gigawatts.
- **Make power on site.** About a third of the planned US data centres, mostly with gas.

### Cooling

Cold plates on the chips take 70 to 90% of the heat into a liquid, and Vera Rubin is cooled by liquid only, with water of 45 °C. PUE is the power the whole building draws for each watt that reaches the computers: 1.52 is the industry average, 1.09 is Google's fleet.

---

## Step 4: The rack and its wires

Compute racks, switch racks, storage racks and a management rack are wired into a **pod**. A factory repeats pods. In a GPU cloud, many customers share the same racks, switches and storage.

### Vera Rubin NVL72 by the numbers

| Item             | Figure                                                              |
|:-----------------|:--------------------------------------------------------------------|
| Compute trays    | 18, each with 4 GPUs, 2 CPUs and one BlueField-4 DPU                |
| Switch trays     | 9, each with 4 switch chips                                         |
| GPUs and CPUs    | 72 and 36                                                           |
| GPU memory       | 20.7 terabytes                                                      |
| NVLink           | 216 terabytes per second in the rack, 3 for each GPU                |
| Power, estimate  | 180 to 220 kW (SemiAnalysis; NVIDIA gives no total)                 |
| Price, estimate  | about 7.5 to 7.8 million dollars (Bernstein and Morgan Stanley, 2026) |

### Which wire is which

| Network                  | What travels on it                       | Leaves the server through | Crosses the DPU? |
|:-------------------------|:-----------------------------------------|:--------------------------|:-----------------|
| NVLink (scale-up)        | GPU to GPU, inside one rack              | Connectors to the switch trays | No          |
| Scale-out fabric         | GPU to GPU, between racks                | SuperNIC                  | No               |
| Front-end                | Traffic to and from users                | DPU                       | Yes              |
| Storage                  | Data to and from the storage racks       | DPU                       | Yes              |
| In-band management       | Management of the running server         | DPU                       | Yes              |
| Out-of-band management   | The hardware controllers (BMC), 1 gigabit | The controller's own port | No               |

The scale-out fabric is Spectrum-X, which is Ethernet, or Quantum-X, which is InfiniBand.

### Two cards, two jobs

- The **SuperNIC** (ConnectX-9) is the network card of the GPUs: 1.6 terabits per second for each GPU, to GPUs in other racks.
- The **DPU** (BlueField-4) is the network card of the server, with a computer on it: 64 cores, 128 gigabytes of memory, 800 gigabits per second.

---

## Step 5: One question, ten steps

| Step | Name      | Who           | What happens                                                                 |
|:-----|:----------|:--------------|:-----------------------------------------------------------------------------|
| 1    | Client    | Your device   | Packs the system prompt, the conversation and the new message                |
| 2    | Network   | Fibre, routers | About 5 microseconds for each kilometre, one way                            |
| 3    | Gateway   | CPU           | Checks the key, the token limit and the content; picks a server              |
| 4    | Tokenizer | CPU           | Turns text into numbers                                                      |
| 5    | Scheduler | CPU           | Puts the request into the running batch                                      |
| 6    | Prefill   | GPU           | Reads the whole prompt                                                       |
| 7    | Decode    | GPU           | Writes one token per pass, about 60 to 117 tokens per second                 |
| 8    | Sampler   | GPU or CPU    | Picks each token                                                             |
| 9    | Stream    | CPU, network card | Turns each token into text and sends it at once                          |
| 10   | Meter     | CPU           | Counts input, cache, output and thinking tokens                              |

Only the network and decode have published timings.

**The network is the cheap part.** A round trip to a building 1,000 kilometres away takes about 10 to 21 milliseconds. The first token of an answer without reasoning takes about 1 to 2.3 seconds.

**The front door counts tokens.** A gateway limits tokens per minute and answers HTTP 429 when you go over. At Anthropic, cache reads do not count against the input limit.

**Text becomes numbers.** For English a token is about four characters. Anthropic says its tokenizer since Claude 4.7 makes about 30% more tokens from the same text. A price per token is not a price per word.

---

## Step 6: Prefill, decode, two caches

|                  | Prefill                      | Decode                       |
|:-----------------|:-----------------------------|:-----------------------------|
| Work             | Reads all prompt tokens at once | Writes one token per pass |
| Limit            | Calculation                  | Memory speed                 |
| You notice it as | Time to the first token      | Tokens per second            |

This is why output is priced higher than input: the prompt is read in one pass, the answer needs a pass for every token.

|                | KV cache                                          | Prompt cache                                                        |
|:---------------|:--------------------------------------------------|:--------------------------------------------------------------------|
| What it is     | Working memory for one request                    | A copy of the start of the prompt                                   |
| How long       | Until the request ends                            | 5 minutes by default at Anthropic, 30 minutes at OpenAI             |
| Remember       | About 66 gigabytes for 128,000 tokens of Llama 3.1 405B (our arithmetic) | Exact match only; a read costs 2.5 to 10% of fresh input      |

After a miss, the whole history is prefilled again.

**You never ride alone.** The weights are read once per pass for everyone in the batch. When an answer ends, a new request takes its seat at the next pass. Memory limits the batch, because each request needs its own KV cache.

**Thinking takes the time.** GPT-6.2 Sol shows its first answer token after about 2 seconds at low effort and 14 seconds at high effort. Claude Opus 5.5 at maximum effort takes up to about 6 minutes.

**Energy.** Google measured 0.24 watt-hours for its median Gemini text prompt. Microsoft Research estimates 4.3 watt-hours for an answer of reasoning length. Epoch AI estimates about 40 watt-hours for a prompt of 100,000 tokens.

---

## Step 7: What a token costs

Claude Opus 5.5, list prices of November 2026, for one million tokens:

| Line                                   | Price  |
|:---------------------------------------|:-------|
| Input                                  | $4.00  |
| Output, and thinking billed as output  | $20.00 |
| Cache write (5 minutes)                | $5.00  |
| Cache read                             | $0.20  |

### Why agents use so many tokens

An agent works in round trips. The model asks for a tool, the agent runs it, adds the result and sends the whole conversation again, because the model keeps no memory between requests. Gartner says agents need 5 to 30 times more tokens for a task than a standard chatbot.

Example with five requests: the first writes 20,000 tokens to the cache, each later one adds 3,000 new tokens and reads back 20,000, then 23,000, 26,000 and 29,000. With 500 output tokens for each request (our example):

| Line        | Tokens  | With the cache | Without a cache |
|:------------|:--------|:---------------|:----------------|
| Input       | 130,000 | 0              | $0.52           |
| Cache write | 32,000  | $0.16          | 0               |
| Cache read  | 98,000  | $0.0196        | 0               |
| Output      | 2,500   | $0.05          | $0.05           |
| **Bill**    |         | **$0.23**      | **$0.57**       |

This is list-price arithmetic, not an invoice.

### Tokens are not dollars

The same example with 100 requests: 16,533,000 tokens read from the cache, 317,000 written to it, 50,000 output, 16.9 million in all. This is our own arithmetic on an illustrative task, not a measurement.

| Kind         | Share of the tokens | Share of the dollars |
|:-------------|:--------------------|:---------------------|
| Cache reads  | 97.8%               | 56%                  |
| Cache writes | 1.9%                | 27%                  |
| Output       | 0.3%                | 17%                  |
| New input    | 0                   | 0                    |

At the list prices of Claude Opus 5.5 the task costs $5.89 with the cache ($3.307 + $1.585 + $1.00) and $68.40 without: the cache cuts the bill by about 91%.

### Cost to make, price to buy

No vendor publishes its cost per token. What is published is the output for each unit of power: NVIDIA's own chart gives Vera Rubin 700,000 tokens per second for each megawatt (March 2026). List prices of frontier models are $10 to $40 for one million output tokens (November 2026). The list price is not all profit: it also has to pay for hardware, building, electricity, staff, research, training and free users.

### Cheaper tokens, more of them

The Claude Opus line went from $75 for one million output tokens in March 2024 to $25 in November 2025 and $20 in November 2026. In a year, the average prompt on OpenRouter grew from about 1,500 to over 6,000 tokens. Our reading, not a published forecast: each token gets cheaper, but the number of tokens for a task rises faster. Google alone processed over 3.2 quadrillion tokens a month in May 2026.

---

## What comes next

All of this traffic enters and leaves each server through a network card. That card is where lesson 6.3, "Protecting the AI Factory", puts a firewall.

---

## Sources

### Growth and power

- NVIDIA's chart of model size by era, with data from Epoch AI: the four machines and their years.
- "How much energy does Google's AI use? We did the math", Google Cloud, 21 August 2025. <https://cloud.google.com/blog/products/infrastructure/measuring-the-environmental-impact-of-ai-inference>
- "Powering Intelligence: Analyzing Artificial Intelligence and Data Center Energy Consumption", EPRI, May 2024. <https://esca.epri.com/products/3002028905/>
- "Training compute of frontier AI models grows by 4-5x per year", Epoch AI, 28 May 2024. <https://epoch.ai/blog/training-compute-of-frontier-ai-models-grows-by-4-5x-per-year>
- "How Scaling Laws Drive Smarter, More Powerful AI", NVIDIA, 12 February 2025. <https://blogs.nvidia.com/blog/ai-scaling-laws/>
- gpt-oss-120b model card, Hugging Face, August 2025. <https://huggingface.co/openai/gpt-oss-120b>
- "How much does a GW of data center capacity actually cost", Investing.com, 1 November 2025. <https://www.investing.com/news/stock-market-news/how-much-does-a-gw-of-data-center-capacity-actually-cost-4314046>
- "Bernstein estimates AI data center costs at $34.6B–$39.5B per gigawatt", Phemex News, 10 October 2026. <https://phemex.com/news/article/bernstein-estimates-ai-data-center-costs-at-346b395b-per-gigawatt-99408>
- "Morgan Stanley sees US data center costs climbing to $49B per gigawatt", Crypto Briefing, 3 November 2026. <https://cryptobriefing.com/morgan-stanley-data-center-costs-49b-gigawatt/>
- "Transcript: NVIDIA (NVDA) Q2 FY27 earnings conference call", The Singju Post, 26 August 2026. <https://singjupost.com/transcript-nvidia-nvda-q2-fy27-earnings-conference-call/>
- "Today in Energy" (id 65244), U.S. Energy Information Administration, 12 May 2025. The number of homes per gigawatt is our arithmetic. <https://www.eia.gov/todayinenergy/detail.php?id=65244>

### Who pays

- "AWS grows 39% and Amazon will spend even more on AI in 2027", The Next Web, 31 October 2026. <https://thenextweb.com/news/amazon-q3-earnings-aws-39-free-cash-flow-2027-capex>
- "Alphabet (GOOG) Q3 2026 earnings summary", Quartr, 29 October 2026. <https://quartr.com/events/alphabet-goog-q3-2026_3ebmqmdr>
- "Microsoft (MSFT) Q1 earnings report 2027", CNBC, 28 October 2026. <https://www.cnbc.com/2026/10/28/microsoft-msft-q1-earnings-report-2027.html>
- "Meta Reports Third Quarter 2026 Results", Meta, 21 October 2026. <https://investor.atmeta.com/investor-news/press-release-details/2026/Meta-Reports-Third-Quarter-2026-Results/default.aspx>
- "Follow the CAPEX: 2025 Retrospective", Platformonomics, 25 February 2026. <https://platformonomics.com/?p=34926>
- "AI's energy appetite is outpacing deployment of AI-based climate solutions: IEA", Eco-Business, 11 May 2026. <https://www.eco-business.com/news/ais-energy-appetite-is-outpacing-deployment-of-ai-based-climate-solutions-iea/>

### Racks, grid and cooling

- "Liquid Cooling Options: RDHx, Direct-to-Chip, Immersion", Data Center Knowledge, 25 August 2026. <https://www.datacenterknowledge.com/cooling/liquid-cooling-options-rdhx-direct-to-chip-immersion>
- "DGX GB200 User Guide: Hardware", NVIDIA, read on 29 November 2026. <https://docs.nvidia.com/dgx/dgxgb200-user-guide/hardware.html>
- "NVL72 AI Factory (GB300 NVL72): System Hardware & Components", NVIDIA, 15 September 2026. <https://docs.nvidia.com/enterprise-reference-architectures/nvl72-ai-factory/latest/components.html>
- "Vera Rubin – Extreme Co-Design: An Evolution", SemiAnalysis, 25 February 2026. <https://newsletter.semianalysis.com/p/vera-rubin-extreme-co-design-an-evolution>
- "How long it actually takes to power a data center in 2026", Construction Owners, 1 July 2026. <https://www.constructionowners.com/insights/how-long-it-actually-takes-to-power-a-data-center-in-2026-a-u-s-market-by-market-reality-check>
- "Data centers' share of US electricity seen doubling by 2030", E&E News, 26 February 2026. <https://eenews.net/articles/data-centers-share-of-us-electricity-seen-doubling-by-2030>
- "Constellation Q3 updates", ANS Nuclear Newswire, 12 November 2026. <https://www.ans.org/news/article-8576/constellation-q3-updates-new-peak-uprates-restart-midterm-elections/>
- "Meta announces 'landmark' agreements for new nuclear", World Nuclear News, 9 January 2026. <https://world-nuclear-news.org/articles/meta-announces-landmark-agreements-for-new-nuclear>
- "New supply agreement expands Talen-Amazon partnership", World Nuclear News, 12 June 2025. <https://world-nuclear-news.org/articles/new-supply-agreement-expands-talen-amazon-partnership>
- "The growing PUE advantage of larger data centers", Uptime Intelligence, 6 August 2026. <https://intelligence.uptimeinstitute.com/resource/growing-pue-advantage-larger-data-centers>
- "Operating sustainably", Google Data Centers, read on 29 November 2026. <https://www.datacenters.google/operating-sustainably>

### The pod and its networks

- "NVIDIA Vera Rubin POD: Seven Chips, Five Rack-Scale Systems, One AI Supercomputer", NVIDIA Technical Blog, 16 March 2026. <https://developer.nvidia.com/blog/nvidia-vera-rubin-pod-seven-chips-five-rack-scale-systems-one-ai-supercomputer>
- "Inside the NVIDIA Rubin Platform: Six New Chips, One AI Supercomputer", NVIDIA Technical Blog, 5 January 2026. <https://developer.nvidia.com/blog/inside-the-nvidia-rubin-platform-six-new-chips-one-ai-supercomputer/>
- "DGX VR NVL72 User Guide: Hardware", NVIDIA, 5 November 2026. <https://docs.nvidia.com/dgx/dgxvr-user-guide/hardware.html>
- "NVIDIA Vera Rubin NVL72", NVIDIA product page, read on 29 November 2026. <https://www.nvidia.com/en-us/data-center/vera-rubin-nvl72/>
- "NVLink", NVIDIA product page, read on 29 November 2026. <https://www.nvidia.com/en-us/data-center/nvlink/>
- "Nvidia Vera Rubin Rack Price Soars to $7.8 Million", BigGo Finance, 22 May 2026. <https://finance.biggo.com/news/MrEuTZ4BX0tZvRTv67Pr>
- "Spectrum-X", NVIDIA product page, read on 29 November 2026. <https://www.nvidia.com/en-us/networking/spectrumx/>
- "Quantum-X800 InfiniBand Platform", NVIDIA product page, read on 29 November 2026. <https://www.nvidia.com/en-us/networking/products/infiniband/quantum-x800/>
- "Key Components of the DGX SuperPOD" (GB200), NVIDIA, 19 November 2025. <https://docs.nvidia.com/dgx-superpod/reference-architecture-scalable-infrastructure-gb200/latest/dgx-superpod-components.html>
- "Network Fabrics" (DGX SuperPOD B300 XDR), NVIDIA, 2 September 2026. <https://docs.nvidia.com/dgx-superpod/reference-architecture/scalable-infrastructure-b300-xdr/latest/network-fabrics.html>
- "NVIDIA Ethernet SuperNICs", NVIDIA product page, read on 29 November 2026. <https://www.nvidia.com/en-us/networking/products/ethernet/supernic/>
- "NVIDIA Launches BlueField-4: The Processor Powering the Operating System of AI Factories", NVIDIA, 28 October 2025. <https://blogs.nvidia.com/blog/bluefield-4-ai-factory/>

### One request

- "AI gateway capabilities in Azure API Management", Microsoft Learn, 25 June 2026. <https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities>
- "Rate limits", Anthropic, read on 29 November 2026. <https://platform.claude.com/docs/en/api/rate-limits>
- "Streaming messages", Anthropic, read on 25 November 2026. <https://platform.claude.com/docs/en/build-with-claude/streaming>
- "Text Generation Inference", Hugging Face, read on 29 November 2026. <https://huggingface.co/docs/text-generation-inference/index>
- "NVIDIA Dynamo", NVIDIA, read on 29 November 2026. <https://developer.nvidia.com/dynamo>
- "Light transmission and refractive index", Open Exam Prep, read on 29 November 2026. <https://open-exam-prep.com/study-guides/foa-cfot/fiber-optic-fundamentals/light-transmission-refractive-index>
- "Dissecting Latency in the Internet's Fiber Infrastructure", arXiv 1811.10737, 26 November 2018. <https://arxiv.org/abs/1811.10737>
- "Understanding and counting tokens", OpenAI Help Center, read on 25 November 2026. <https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them>
- "Language Model Tokenizers Introduce Unfairness Between Languages", arXiv 2305.15425. <https://arxiv.org/abs/2305.15425>
- "Mastering LLM Techniques: Inference Optimization", NVIDIA Technical Blog, 17 November 2023. <https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/>
- DeepSeek-V3 model card, Hugging Face, read on 29 November 2026. <https://huggingface.co/deepseek-ai/DeepSeek-V3>
- "The Llama 3 Herd of Models", arXiv 2407.21783, July 2024. <https://arxiv.org/html/2407.21783>
- "Prompt caching", OpenAI, read on 25 November 2026. <https://developers.openai.com/api/docs/guides/prompt-caching>
- "Introducing NVIDIA BlueField-4-Powered CMX Context Memory Storage Platform", NVIDIA Technical Blog, 16 March 2026. <https://developer.nvidia.com/blog/introducing-nvidia-bluefield-4-powered-inference-context-memory-storage-platform-for-the-next-frontier-of-ai/>
- "Orca: A Distributed Serving System for Transformer-Based Generative Models", USENIX OSDI, July 2022. <https://www.usenix.org/conference/osdi22/presentation/yu>
- "LLM Leaderboard", Artificial Analysis, read on 29 November 2026. <https://artificialanalysis.ai/leaderboards/models>
- Model pages for Claude Opus 5.5 and GPT-6.2 Sol, Artificial Analysis, read on 29 November 2026. <https://artificialanalysis.ai/models/claude-opus-5-5>, <https://artificialanalysis.ai/models/gpt-6-2-sol>
- "Energy Use of AI Inference: Efficiency Pathways and Test-Time Compute", Microsoft Research, September 2025. <https://www.microsoft.com/en-us/research/publication/energy-use-of-ai-inference-efficiency-pathways-and-test-time-compute>
- "How much energy does ChatGPT use?", Epoch AI, 7 February 2025. <https://epoch.ai/gradient-updates/how-much-energy-does-chatgpt-use>

### Prices and use

- "Pricing", Anthropic, read on 25 November 2026. <https://platform.claude.com/docs/en/about-claude/pricing>
- "Pricing", OpenAI, read on 25 November 2026. <https://developers.openai.com/api/docs/pricing>
- "Gemini Developer API pricing", Google, read on 25 November 2026. <https://aistudio.google.com/docs/pricing>
- "Extended thinking", Anthropic, read on 25 November 2026. <https://platform.claude.com/docs/en/build-with-claude/extended-thinking>
- "Prompt caching", Anthropic, read on 25 November 2026. <https://platform.claude.com/docs/en/build-with-claude/prompt-caching>
- "Manage costs effectively", Claude Code Docs, Anthropic, read on 25 November 2026. <https://code.claude.com/docs/en/costs>
- Gartner press release on inference cost, 25 March 2026. <https://www.gartner.com/en/newsroom/press-releases/2026-03-25-gartner-predicts-that-by-2030-performing-inference-on-an-llm-with-1-trillion-parameters-will-cost-genai-providers-over-90-percent-less-than-in-2025>
- "Scaling Token Factory Revenue and AI Efficiency by Maximizing Performance per Watt", NVIDIA Technical Blog, 25 March 2026. <https://developer.nvidia.com/blog/scaling-token-factory-revenue-and-ai-efficiency-by-maximizing-performance-per-watt/>
- "Introducing the next generation of Claude", Anthropic, March 2024. <https://www.anthropic.com/news/claude-3-family>
- "Introducing Claude Opus 4.5", Anthropic, November 2025. <https://www.anthropic.com/news/claude-opus-4-5>
- "LLM inference prices have fallen rapidly but unequally", Epoch AI, read on 25 November 2026. <https://epoch.ai/data-insights/llm-inference-price-trends>
- "State of AI: 100 Trillion Token Study", OpenRouter and a16z, read on 25 November 2026. <https://openrouter.ai/state-of-ai>
- Google I/O 2026 opening keynote, Google, 19 May 2026. <https://blog.google/innovation-and-ai/sundar-pichai-io-2026/>
