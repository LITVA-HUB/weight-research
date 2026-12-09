# Weight Research — English summary

**Weight** is an experimental family of generators and controllers trained on neural-network weights. A **Nano** is a resulting language model. We distinguish full-checkpoint generation, initialization before normal training, and targeted patches to an existing model.

- **Training efficiency:** Weight initialization reached 1.35 nats per byte in a median of 80 steps versus 150 for mean-weight initialization across nine paired runs. Pre-training cost for Weight is excluded.
- **Whole-weight generation:** Nano v102 achieved 2.4891 vs 2.5600 bits per byte on one development-selected Wikipedia layout against a 1,200-step warm control. No individual Nano fine-tuning was used for the export; this is a text prediction result.
- **Model comparisons:** Nano v33 is close to Qwen2.5-0.5B Base on a 1,152-item evaluation spanning four test subsets. Qwen3-0.6B Base scored higher than Nano v33 on all four subsets. Test-specific performance is not a general intelligence claim.
- **URAN, a separate vision experiment:** URAN takes a single face image and estimates nine visible skin features plus coarse localization maps for five of them. Weight searches for targeted corrections to an existing vision model. Screening 200,000 proposed patches produced a finalist scoring 47.09 AP vs a 48.59 baseline on a 300-image development split. The historical comparison uses a different split; the original ensemble still leads the single-encoder branch with its tested patch.

See [figures and data](README.md), [methods](METHODS.md), [the experiment chronology](TIMELINE.md), [URAN's model description](URAN.md) and [the full Russian report](REPORT.md). The repository can regenerate its plots and check aggregate numbers. It does not contain model weights, training records or personal photos and has not been peer reviewed.
