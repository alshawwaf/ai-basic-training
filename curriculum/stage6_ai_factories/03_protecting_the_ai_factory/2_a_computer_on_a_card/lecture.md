# A Computer on a Card

"We have BlueField-3 in every server" sounds like a yes to a firewall on the card. It is only half an answer. The same card can work as a small computer or as a plain network adapter, and only the first can run a firewall.

## What makes the card a computer

You know the **DPU** from the last two lessons: a network card with its own processor. NVIDIA's BlueField-3 has 16 Arm cores, 32 GB of its own memory and a 128 GB solid-state disk. It runs its own Linux, with its own login. The server's network cables end in this card.

This gives you something new: a second computer in the path of the traffic, which does not depend on the first. If the operating system of the server crashes or is taken over, the card runs on. It works like a small security appliance that sits inside the server and draws power from it.

NVIDIA announced the next card, BlueField-4, in October 2025, with 64 cores and 800 gigabits per second. Check Point's support article sk184795 lists it, but in December 2026 every documented procedure is still written for BlueField-3.

## The mode decides

| Mode | The Arm cores | Can a firewall run? |
|:-----|:--------------|:--------------------|
| **DPU mode** | On, and in the path of the traffic | Yes. DPU cards ship like this |
| **NIC mode** | Off | No. SuperNIC cards ship like this |
| **Zero Trust mode** | On, and locked against the host | Check sk184795 before you plan with it |

The trap is the word SuperNIC. In many GPU servers it is a BlueField-3 too, bought for GPU traffic, and by default its cores are off. (The rack in the lesson before used another chip, the ConnectX-9.) A customer can therefore own hundreds of BlueField-3 cards without one place for a firewall.

The way back is a change of configuration, but it touches the network path of a running server. Ask about the mode in the first meeting, before anybody draws a design.

## The speed on the box is not the speed in the rack

The B3240 model reaches 400 gigabits per second, the B3220 model 200. Three things around the card can set a lower limit.

- **The slot.** The card wants a PCIe slot of generation 5 with 16 lanes, which carries 512 gigabits per second before overhead. A generation 4 slot carries half: 256. That is too little for a 400-gigabit port.
- **The cable and the switch.** The optical module and the switch port must run at the same speed as the card.
- **The power.** The B3220 and the B3240 need an extra 8-pin power cable besides the slot.

None of these numbers is the throughput of the firewall. They describe the road. How fast the firewall can check the cars is a separate figure, in the step The Firewall on the Card.

## Names you will read in every install

The names look cryptic, but they follow a pattern. `p0` and `p1` are the two real ports towards the network. `pf0hpf` and `pf1hpf` are the server's side of the same two channels, as the card sees it. A firewall stands between the two ends: `p0` on one side, `pf0hpf` on the other.

Two more names are for management. `oob_net0` is the card's own 1-gigabit port; "oob" means out of band. `tmfifo_net0` is a private link over PCIe, through which an administrator on the server logs in to the card.

You will also meet three software words. The **BFB** is the software bundle that is written onto the card. **DOCA** is NVIDIA's framework for programs on it. **DOCA-Host** is the driver package on the server.

> **Security angle:** Be exact about the word "separate". In DPU mode the card steers the traffic, so root on the server stands outside that path. But root keeps a management link to the card. By default the server's command line can even switch the card to NIC mode, where no firewall runs. NVIDIA documents a lock for that command, and Zero Trust mode blocks it.

<!-- next callout -->

> **Takeaway:** Never stop at "we have BlueField-3". Ask in which mode the card runs, in which slot it sits and what is plugged into it.
