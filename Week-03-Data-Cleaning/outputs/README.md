# Synthetic demonstration outputs

These files were generated from `data/synthetic_raw_events.csv`, which contains invented example events and deliberately introduced data-quality defects. They are included to demonstrate how the pipeline records retained rows, quarantined rows and quality metrics.

**These outputs are not real REES46 dataset results and must not be reported as actual business/customer findings.**

Run the pipeline again to regenerate them:

```bash
python src/preprocessing.py --input data/synthetic_raw_events.csv --output-dir outputs --synthetic-demo
```
