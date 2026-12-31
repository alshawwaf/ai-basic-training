# Managing Many Tenants

One company runs the building, and twenty others run models in it. None of them may see the rules or logs of another. Yet nobody wants twenty management servers. Check Point answers this with a product you may already know: Multi-Domain management.

## One server, separate Domains

There are two roles. The **Data Center Provider** owns the management server. The **End-Customer**, also called the tenant, owns the workloads and installs the firewall on the cards.

The provider runs one Multi-Domain Security Management Server. Each tenant gets a **Domain** of its own: its own objects, rules, administrators and logs. An administrator of tenant B logs in to Domain B and never sees Domain A. For a small installation, a single Security Management Server or Smart-1 Cloud is supported as well.

## The problem that addresses create

In a classic network a server keeps its address for years. AI services often run in **Kubernetes**, which starts and stops containers all day. Its smallest unit is the **pod**. A restarted pod usually comes back with a new address, and a rule that names the old address no longer matches.

The answer is to name the pod by its **label**, a tag that the platform team gives it, for example `app=inference`. The label stays the same through every restart. A rule with a label therefore stays correct, but somebody must tell the firewall which address wears the label right now.

Two components do that work:

- The **CloudGuard Controller** is part of management. It reads the pods and labels from the tenant's cluster.
- The **Group Policy Controller**, or GPC, is a Security Gateway that serves as the identity hub of one Domain. It receives the identities and shares them with all gateways of that tenant.

## Three flows, three paths

| Flow | Path | Through the GPC? |
|:-----|:-----|:-----------------|
| Policy | Domain to each gateway | No |
| Identities | Cluster, CloudGuard Controller, GPC, gateways | Yes |
| Logs | Each gateway to its Domain | No |

The name Group Policy Controller invites a mistake: it does not hand out policy. If you install only on the GPC, every gateway keeps the old rules. Select the GPC and each gateway when you install.

The separate paths have a good side. Suppose the platform team adds ten pods with the label `app=inference`. The identities travel along their own path, and the content of the object grows by ten addresses. The rule has not changed, so you publish nothing and install nothing. Only the first import of such an object needs one policy install.

They also help you to find a fault. A new rule does not work, but labels do: look at the install. The rules work, but a new pod is not recognised: look at the GPC and the controller. Neither fault shows in the other path.

## What a label is worth

A label moves trust to a new place. Whoever may set `app=inference` in the cluster decides which pod the inference rule covers. The firewall administrator writes the rule, and the platform team fills it.

That is a gain in speed and a question of rights. Before you use labels in a rule, ask who can change them, and if that change is logged in the cluster.

> **Security angle:** Test the wall between tenants before the first real one moves in. Create two test Domains, log in as the administrator of the second, and look for objects and logs of the first. Then attempt a connection between their servers. Domains separate the management; the rules on the cards separate the traffic. You want to show both.

<!-- next callout -->

> **Takeaway:** Every tenant has its own Domain. Policy and logs run directly between the Domain and the gateways, and only identities pass through the GPC.
