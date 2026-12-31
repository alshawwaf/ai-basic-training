# The Bill and the Power

A network project is planned in ports and throughput. An AI factory is planned in **gigawatts**, because power is what runs out first. One gigawatt is 1,000 megawatts. Running all year, it is the electricity of about 840,000 [average American homes](https://www.eia.gov/todayinenergy/detail.php?id=65244). Whoever knows this unit can follow the customer's plan.

## What a gigawatt buys

Bernstein estimated the bill at [about 35 billion dollars per gigawatt](https://www.investing.com/news/stock-market-news/how-much-does-a-gw-of-data-center-capacity-actually-cost-4314046) in November 2025, for racks of NVIDIA's GB200 generation. The dollar column is our arithmetic on the shares.

| Line | Share | Dollars |
|:--|:--|:--|
| GPUs | 39% | 13.7 billion |
| Electrical and mechanical systems | close to a third | 11.7 billion |
| Networking | 13% | 4.6 billion |
| Cooling | 4% | 1.4 billion |
| CPUs | 3% | 1.1 billion |

The second line is the surprise. Generators and turbines are about 6% of the whole bill, transformers 5%, and the batteries that bridge a power failure (UPS) 4%. The line costs more than twice as much as the network. The published summary does not say whether cooling is counted inside it.

Newer totals are mostly higher: [34.6 to 39.5 billion](https://phemex.com/news/article/bernstein-estimates-ai-data-center-costs-at-346b395b-per-gigawatt-99408) from Bernstein (October 2026), [about 49 billion](https://cryptobriefing.com/morgan-stanley-data-center-costs-49b-gigawatt/) from Morgan Stanley for a Vera Rubin site (November 2026), and [about 60 billion](https://singjupost.com/transcript-nvidia-nvda-q2-fy27-earnings-conference-call/) from NVIDIA, which sells the chips (August 2026).

Four buyers pay most of it. In October 2026 their [guidance for the year](../sources.md) was capital spending of about 220 billion dollars (Amazon), 195 to 205 (Alphabet), about 170 (Microsoft) and 135 to 145 (Meta). Together that is about 730 billion, against [416 billion in 2025](https://platformonomics.com/?p=34926). The sum is ours, and Microsoft's year ends in June, so the periods do not match exactly.

## One cabinet draws the power of a whole row

Server rooms were built for racks of [5 to 10 kilowatts](https://www.datacenterknowledge.com/cooling/liquid-cooling-options-rdhx-direct-to-chip-immersion). NVIDIA's cabinets with 72 GPUs have the size of a normal rack and a different appetite.

| Rack | Power | Old racks with the same power |
|:--|:--|:--|
| GB200 NVL72 | about 120 kW | 12 to 24 |
| GB300 NVL72 | up to 142 kW | 14 to 28 |
| Vera Rubin NVL72 | 180 to 220 kW | 18 to 44 |

The first two figures are NVIDIA's. The third is [an estimate by SemiAnalysis](https://newsletter.semianalysis.com/p/vera-rubin-extreme-co-design-an-evolution), because NVIDIA gives no total.

Almost every watt comes out again as heat, more than air can carry away. Cold plates on the chips take 70 to 90% of it into a liquid. Vera Rubin is cooled [by liquid only](https://blogs.nvidia.com/blog/liquid-cooling-ai-factories/), which enters at 45 °C. The waste is measured as **PUE**: the power the whole building draws for each watt that reaches the computers. The industry average is [1.52](https://intelligence.uptimeinstitute.com/resource/growing-pue-advantage-larger-data-centers), Google's fleet runs at [1.09](https://www.datacenters.google/operating-sustainably).

## Chips take months, the grid takes years

Before about 2022 a large site was connected to the grid in 12 to 18 months. A connection now takes [about four years on average in the United States, and about seven in Northern Virginia](https://www.constructionowners.com/insights/how-long-it-actually-takes-to-power-a-data-center-in-2026-a-u-s-market-by-market-reality-check) for 100 megawatts (JLL, 2026). Large transformers alone take two to four years.

So buyers go around the queue:

- **Restart a reactor.** Crane, the former Three Mile Island Unit 1, will give [835 megawatts](https://www.ans.org/news/article-8576/constellation-q3-updates-new-peak-uprates-restart-midterm-elections/) to Microsoft for 20 years, from the second half of 2027.
- **Sign for nuclear power.** Meta signed for [up to 6.6 gigawatts](https://world-nuclear-news.org/articles/meta-announces-landmark-agreements-for-new-nuclear) by 2035, Amazon for [1.92 gigawatts](https://world-nuclear-news.org/articles/new-supply-agreement-expands-talen-amazon-partnership) from Talen.
- **Make power on site.** [About a third](https://eenews.net/articles/data-centers-share-of-us-electricity-seen-doubling-by-2030) of the planned US data centres will do this, mostly with gas.

> **Security angle:** The bill explains the first objection you will hear: "Security must not slow the GPUs." At 13.7 billion dollars per gigawatt, a control that takes even 1% of GPU time wastes 137 million dollars of hardware. A control that runs beside the GPUs, on the network card, avoids that argument.

<!-- next callout -->

> **Takeaway:** Ask an AI factory for its megawatts before its square metres. GPUs are the largest line of the bill, and the grid is the longest wait.
