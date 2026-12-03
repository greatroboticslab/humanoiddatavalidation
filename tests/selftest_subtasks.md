# Subtask check: planted-error self-test

20 subtasks the judge said MATCH, from 15 videos. Model: vllm / Qwen/Qwen3.8-27B. Errors: 0.

| Planted error | Expected | Caught |
|---|---|---|
| Task from an unrelated video on real frames + speech | NO | 20/20 (100%) |
| Real task on frames + speech from an unrelated video | NO | 20/20 (100%) |
| Original asked again | still YES/PARTLY | 20/20 (100%) |
| Every NO comes with a correct task | correct_task given | 40/40 |

## Misses


## Example corrections (task from an unrelated video)

- `-Wfvq-j5Lmk` T1.1 (real: "Emphasize the need to enable farmers to aggressively implement programs focused on carbon drawdown."), planted "Highlight the trend of future-driven investors channeling funds into vertical farming or precision agriculture." -> correct: "Highlight the importance of focusing on real carbon outcomes, such as drawn-down carbon and low carbon intensity, for farmers."
- `78_1abjPvHk` T1.2 (real: "Describe the eco-friendly methods used in sustainable farming, such as crop rotation and natural fertilizers."), planted "Explain the injection method of vaccination." -> correct: "Introduce sustainable farming practices and their benefits for the environment."
- `7FaHGqVmAag` T2.2 (real: "Describe high pressure aeroponics and its benefits."), planted "See the mention of irrigation systems, drought-resistant seeds, and greenhouse operations becoming essential." -> correct: "See the explanation of how the closed misting system reduces evaporation and allows roots to absorb nutrients efficiently due to oxygen exposure."
- `14OIYdMNHS4` T3.2 (real: "Outline the regulatory and compliance steps required for an edible insect business."), planted "Point out the grass seeds on top of the clover after the plants have gone to seed." -> correct: "Explain the regulatory compliance requirements for edible insect businesses, including food safety and labeling."
- `-pgaBJv-L7A` T1.2 (real: "Note the significant benefits of precision farming, including reduced waste, environmental impact, and higher yields."), planted "Detail how AI can be used for weather forecasting to aid in planning farming activities." -> correct: "Describe how precision farming uses GPS and data analytics to improve crop yields and reduce waste."
- `78_1abjPvHk` T5.3 (real: "Urge to subscribe for more eco-friendly insights and share the message."), planted "Focus on the personal favorite, dwarf cherry tomatoes, as a recommended indoor plant." -> correct: "Encourage viewers to subscribe and share the video to help build a sustainable future."