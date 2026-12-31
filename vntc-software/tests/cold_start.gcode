; chamber and dryer never start in the same minute. Timers don't run here, so the minute ends by hand.
DRY_START TEMP=45 HOURS=6
_EXPECT DRYER=45
M141 S45
_EXPECT CHAMBER=0
_COLD_NEXT
_EXPECT CHAMBER=45 DRYER=45
; a change while hot goes through at once
M141 S40
_EXPECT CHAMBER=40
CHAMBER_OFF
DRY_STOP
_EXPECT CHAMBER=0 DRYER=0
; the chamber was last: the dryer waits, and turning all heaters off forgets it
M141 S45
DRY_START TEMP=45 HOURS=6
_EXPECT CHAMBER=45 DRYER=0
TURN_OFF_HEATERS
_COLD_NEXT
_EXPECT CHAMBER=0 DRYER=0
; M191 must not wait for a heater that never starts
_COLD_NEXT
DRY_START TEMP=45 HOURS=6
M191 S45
_EXPECT CHAMBER=45 DRYER=45
_LAST_LINE
