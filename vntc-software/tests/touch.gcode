; offline, the switch always "clicks" at the lowest allowed point
; no saved touch: the paper height is used
PRINT_START BED=60 TEMP=210 TOOL=0
_EXPECT TOOL=0
_EXPECT_POS OZ=0
PRINT_END
TOUCH_SAVE
_EXPECT TOOL=-1
_EXPECT_VAR NAME=t0_touch VALUE=-1
_EXPECT_VAR NAME=t3_touch VALUE=-1
_SET_OFFSETS
; from now on 0.5 lower than saved, for every tool of the print
PRINT_START BED=60 TEMP=210 TOOL=0
_EXPECT TOOL=0
_EXPECT_POS OZ=-0.5
M104 T1 S210
T1
_EXPECT_POS OX=0.25 OZ=-0.6
T0
_EXPECT_POS OZ=-0.5
PRINT_END
_EXPECT TOOL=-1
_EXPECT_POS OZ=0
; without leveling the switch at the edge tells nothing about the middle
LEVEL_EVERY_PRINT ON=0
PRINT_START BED=60 TEMP=210 TOOL=0
_EXPECT_POS OZ=0
; a new paper height forgets the touch of that tool only
M104 T1 S210
CAL_HEIGHT_GO TOOL=1 TEMP=210
CAL_HEIGHT_SAVE
_EXPECT_NONE NAME=t1_touch
_EXPECT_VAR NAME=t0_touch VALUE=-1
TOUCH_SAVE TOOL=1
_EXPECT_VAR NAME=t1_touch VALUE=-1
_LAST_LINE
