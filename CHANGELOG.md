# Changes

Each version's section is shown in the app as "What's new" when it is offered as an update.

## 0.3.1
- The model now updates itself like the program: no new download of the installation for a new model. If you have 0.2, KidneyCyst downloads the new model KC016 (about 240 MB) in the background and uses it from the next start; until then it keeps using the model it has.
- New model KC016 (for those coming from 0.2): trained on all 1013 outlined images, now including Run 1 and Run 5 (3 dpf larvae). On runs it had not seen, 90% of areas were within 10% of the manual outline. One model instead of three, so detection is about 3 times faster. Measured areas change slightly compared with 0.2; results record which model made them, so do not mix areas from the two in one comparison without checking.
- Review list: on each plate, the fifth of the outlines the model is least sure about is marked "check first" and comes right after the flagged images. On faint 3 dpf plates this holds about two thirds of the outlines that are more than 10% off; on bright plates it helps less.

## 0.3.0
**New download needed** (a new model is included).
- New model, KC016: trained on all 1013 outlined images, now including Run 1 and Run 5 (3 dpf larvae). On runs it had not seen, 90% of areas were within 10% of the manual outline (was 88%); on 3 dpf faint kidneys, 69% (was 45%).
- Measured areas change slightly compared with 0.2. Results record which model made them; do not mix areas from the two versions in one comparison without checking.
- One model instead of three, so detection is about 3 times faster. Fast mode and the model choice are gone.

## 0.2.0
- Review screen: a floating brightness & contrast panel (press I), like Fiji's: histogram with draggable limits, brightness, contrast, gamma, colours (grey, green, fire, inverted), Auto and Reset. It changes only how the image looks.
- KidneyCyst now updates itself: a new version is downloaded in the background and installed the next time you start KidneyCyst (or right away with "Install now"). Your runs and reviews are kept. Turn this off under Help → About.
- Pages use the space on large screens: the start, run and help pages and the review side panels scale up.
- When detection runs on another computer, KidneyCyst says if the copy there is a different version and offers to update it.

## 0.1.0
- First version given to users: detection, review, report, Excel table, QuPath round trip, beta grade and elbow length.
