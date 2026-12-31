# Feature Importance

"Why did you flag this file?" is the first question of every analyst. A forest cannot show you one readable set of rules, but it can say which features it relies on. Before you trust that list, check that it stays the same when the data changes.

## What the number means

Every cut in a tree separates malware from benign files a little better. For each feature, scikit-learn adds up these improvements over all cuts and all trees, and scales them so that they sum to 1. The result is `feature_importances_`.

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_feature_importance_bars.png" alt="Bar chart of the average importance over 20 forests: code_section_size 0.241, file_entropy 0.190, virtual_size_ratio 0.174, import_entropy 0.122, num_imports 0.115, has_packer_sig 0.106, num_sections 0.052.">
  <div class="vis-caption">Average over 20 forests in the lab. The thin lines show how much each value moves from run to run. The top three are the same in every run.</div>
</div>

The ranking fits what you know about packed malware. These are the class averages in the lab data:

| Feature | Malware | Benign | What is behind it |
|:--|--:|--:|:--|
| `code_section_size` | 38,000 | 48,000 | A packer leaves little visible code |
| `file_entropy` | 6.5 | 5.8 | Packed or encrypted content looks random |
| `virtual_size_ratio` | 2.2 | 1.7 | The file unpacks itself in memory |
| `import_entropy` | 3.7 | 4.1 | Fewer kinds of imported functions |
| `num_imports` | 58 | 76 | Imports are hidden until the file runs |
| `has_packer_sig` | 58% | 15% | A known packer left its mark |

## One tree gives a different list every time

Train a tree on another sample of the same files, and the ranking changes. Entropy and virtual size carry nearly the same information, so one tree leans on whichever looks slightly better that day. A forest asks 100 trees, and both features get their share.

The lab puts a number on it. It trains 20 trees and 20 forests, each pair on a fresh bootstrap sample, and measures the spread of every importance. On average the values of a single tree move 2.8 times as much.

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_importance_stability.png" alt="Bar chart of the spread of each importance over 20 runs. The forest is steadier for every feature. The largest spreads of the single tree are virtual_size_ratio with 0.028 and file_entropy with 0.023.">
  <div class="vis-caption">Spread of each importance over 20 runs, where a shorter bar is better. The gain is largest for virtual size and entropy, which repeat each other.</div>
</div>

Changing only the random seed would be an unfair test. The single tree would see the same files each time and look steadier than it is.

## Low importance does not mean useless

`has_packer_sig` ranks sixth of seven, yet it is the best first cut in the data. It is a yes or no question, so a tree can use it only once on the way to a leaf. A number such as entropy can be cut again and again, and each cut adds to its score. Deep trees therefore favour features with many different values.

So treat the list as a first hint. To know what a feature is worth, take it away and measure. In the lab, a forest with only the top four features scores 0.836 instead of 0.844. If speed counts, that can be a good trade.

> **Security angle:** The list is also a plan for evasion. We gave the real malware among the test files the typical benign value for some features. With nothing changed, the lab forest catches 99%. With entropy faked, it catches 71%. With the top three faked, fewer than 2% remain. Keep importances inside the team, and add features that are expensive to fake, such as behaviour in a sandbox.

<!-- -->

> **Takeaway:** Trust an importance list only if it survives new training data. Then guard it, because it tells an attacker what to change first.
