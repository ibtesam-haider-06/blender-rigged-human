# Blender Rigged Human Model

| Name | Enrollment |
|---|---|
| Ibtesam Haider Cheema | 02-136232-020 |

BS Artificial Intelligence, Bahria University Karachi Campus · **[Project report (PDF)](<Blender Rigged Human Model - Ibtesam Haider Cheema - 02-136232-020.pdf>)**

A Python script that builds a simple human figure in Blender, gives it a skeleton with
19 bones and connects both, so the figure can be posed.

![The figure in a T-pose](t-pose.png) ![The figure after moving its bones](pose.png)

## Run it

Open Blender, go to the **Scripting** tab, open `make_human.py` and press **Alt + P**.
The script deletes everything in the open scene first, so use a new file.

To build it without opening the window:

```
blender --background --python make_human.py -- my_human.blend
```

## Files

| File | What it is |
|---|---|
| `make_human.py` | The script |
| `make_human_commented.py` | The same script, with a comment for almost every line |
| `simple_human_rigged.blend` | The finished model |

Tested with Blender 5.3.

## Author

[Ibtesam Haider Cheema](https://github.com/ibtesam-haider-06)
