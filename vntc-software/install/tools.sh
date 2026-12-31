#!/usr/bin/env python3
"""How many tools are fitted on the main board.   ./tools.sh 1|2|4 [printer.cfg]"""
import os, re, shutil, sys, time

def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("1", "2", "4"):
        sys.exit(__doc__)
    n = int(sys.argv[1])
    path = sys.argv[2] if len(sys.argv) > 2 else os.path.expanduser("~/printer_data/config/printer.cfg")
    text = open(path).read()
    head, mark, saved = text.partition("#*# <---------------------- SAVE_CONFIG")
    if not re.search(r"(?m)^(#OFF )?\[include vntc/tool_2\.cfg\]", head):
        sys.exit("This printer.cfg is older. Run install.sh first.")
    if n < 4 and re.search(r"(?m)^\[include vntc/tool_(5|tpu)\.cfg\]", head):
        sys.exit("Tool 5 is on, and it needs tools 1 to 4.")
    for tool, name in ((1, "tool_2"), (2, "tools_3_4"), (3, "tools_3_4")):
        on = tool < n
        head = re.sub(r"(?m)^(#OFF )?(\[include vntc/%s\.cfg\])" % name, r"\2" if on else r"#OFF \2", head)
        block = re.search(r"(?m)^(#OFF )?\[extruder%d\].*\n(?:(?!\s*$|(?:#OFF )?\[).*\n)*" % tool, head)
        if not block:
            sys.exit("[extruder%d] is missing in %s" % (tool, path))
        lines = [re.sub(r"^#OFF ", "", l) for l in block.group(0).splitlines()]
        if not on:
            # Klipper keeps tuned values at the end of the file. Bring them back here, because
            # a leftover [extruder1] there would stop the printer from starting.
            keep = re.search(r"(?m)^#\*# \[extruder%d\]\n((?:#\*# (?!\[).*\n?)*)(?:#\*#[ ]*\n)?" % tool, saved)
            if keep:
                values = [l[4:].replace(" = ", ": ") for l in keep.group(1).splitlines() if l[4:].strip()]
                lines = lines[:1] + values
                saved = saved.replace(keep.group(0), "")
            lines = ["#OFF " + l for l in lines]
        head = head[:block.start()] + "\n".join(lines) + "\n" + head[block.end():]
    shutil.copy(path, "%s.before-tools-%s" % (path, time.strftime("%Y%m%d-%H%M%S")))
    with open(path, "w") as f:
        f.write(head + mark + saved)
    print("Set to %d tool%s. Restart the firmware." % (n, "" if n == 1 else "s"))

main()
