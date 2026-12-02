# Example: Affordability Check (JPY)

> All people, figures, and labels below are **fictional data** for
> demonstration only.

**User:** 月収¥350,000です。家賃¥95,000、食費¥55,000、光熱費¥18,000、
交通費¥12,000、保険¥20,000、貯金目標¥50,000。¥30,000の自転車を買えますか?

**Assistant:** *(calls `safe_to_spend`: income ¥350,000, committed
¥200,000, target ¥50,000, currency JPY)*

Safe-to-spend = 350,000 − 200,000 − 50,000 = **¥100,000.00**. Yes — the
¥30,000 bike fits with ¥70,000 to spare, *if* committed costs are
complete. Assumptions: no unlisted bills; savings target protected
first. Tip: check the bill calendar for quarterly/annual bills due this
month before buying.

**User:** 保険の年払い¥60,000が今月あります。

**Assistant:** Good catch — that's ¥60,000 of committed cost this month.
Revised safe-to-spend: **¥40,000.00**. The bike still fits, barely.
After buying, you'd have ¥10,000 of slack — I'd wait a week past the
insurance debit to be safe.
