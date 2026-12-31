# The Rack and Its Wires

A customer asks: "Your firewall sits on the network card. So it sees all the traffic of our GPUs?" The honest answer is no, and this step gives you the reason. One server has six networks, and only three of them pass the card in question.

## A rack is a stack of trays

Inside NVIDIA's Vera Rubin NVL72 everything is a flat tray that slides out at the front. The **compute tray** is the server of the AI factory.

| In one rack | Figure |
|:--|:--|
| Compute trays | 18, each with 4 GPUs, 2 CPUs and one DPU |
| GPUs and CPUs | 72 and 36 |
| GPU memory | 72 × 288 GB = 20.7 terabytes |
| NVLink switch trays | 9 |
| NVLink speed | 216 terabytes per second, 3 for each GPU |

The figures come from NVIDIA's [user guide](https://docs.nvidia.com/dgx/dgxvr-user-guide/hardware.html) and [product page](https://www.nvidia.com/en-us/data-center/vera-rubin-nvl72/). In January 2026 the company still spoke of 260 terabytes per second. One rack costs [about 7.5 to 7.8 million dollars](https://finance.biggo.com/news/MrEuTZ4BX0tZvRTv67Pr) by the estimates of two banks.

Compute racks, switch racks, storage racks and a management rack together form a **pod**. A factory repeats pods down the hall. In a GPU cloud, many customers share the racks, switches and storage of one pod.

## Six networks leave one server

Think of the server as a building with several doors. Each network has its own door and its own kind of visitor. The last column says whether it crosses the DPU.

| Network | What travels on it | Its door | DPU? |
|:--|:--|:--|:--|
| NVLink | GPU to GPU, inside one rack | Connectors to the switch trays | No |
| Scale-out fabric | GPU to GPU, between racks | SuperNIC | No |
| Front-end | Questions and answers of users | DPU | Yes |
| Storage | Model weights and data | DPU | Yes |
| In-band management | Management of the running server | DPU | Yes |
| Out-of-band management | The hardware controller (BMC) | Its own 1-gigabit port | No |

The first two are the GPU networks. **Scale-up** means that NVLink joins the 72 GPUs of one rack so tightly that they act as one large GPU. **Scale-out** means that a second fabric joins GPUs in different racks. It runs on [Spectrum-X](https://www.nvidia.com/en-us/networking/spectrumx/), which is Ethernet, or on [Quantum-X](https://www.nvidia.com/en-us/networking/products/infiniband/quantum-x800/), which is InfiniBand.

The table is drawn for a Vera Rubin compute tray and simplified. Other designs place the cards differently, so ask for the network plan of the site.

## Two cards that are easy to mix up

Both are network cards, both come from NVIDIA, and both sit in the same tray. The question that separates them is whose card it is.

- The **SuperNIC** (ConnectX-9) is the network card of the GPUs. It moves data to GPUs in other racks, at [1.6 terabits per second for each GPU](https://developer.nvidia.com/blog/inside-the-nvidia-rubin-platform-six-new-chips-one-ai-supercomputer/).
- The **DPU** (data processing unit, here BlueField-4) is the network card of the server, with a small computer on it: 64 processor cores, 128 gigabytes of memory and [800 gigabits per second](https://blogs.nvidia.com/blog/bluefield-4-ai-factory/).

That small computer is the reason why the DPU matters to you. A network card forwards packets. A DPU can also run software that inspects them before the server receives them. The next lesson, "Protecting the AI Factory", puts a firewall there.

> **Security angle:** A control on a card sees only what crosses that card. The DPU sees users, storage and in-band management. It does not see NVLink, the scale-out fabric or the BMC port. If a customer needs tenants kept apart on the GPU networks, that comes from the design of those networks: ask the provider for its partitions. Say this before somebody asks for "all traffic".

<!-- next callout -->

> **Takeaway:** Six networks leave a GPU server and three of them cross the DPU. The DPU guards the server's door to users, storage and management, not the links between GPUs.
