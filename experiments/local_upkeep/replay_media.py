"""Export the learned-relief reference trace and a README animation."""

import argparse
from base64 import b64encode
import json
from math import cos, degrees, sin
from pathlib import Path
import re
from struct import pack

from experiments.local_upkeep.combine import varied_world
from experiments.local_upkeep.learned_relief import EXTENDED_TICKS, UPRIGHT_RADIANS, controller
from experiments.organism_boundary.run import HORIZON
from experiments.local_upkeep.viability_pressure import REFERENCE_SEED


def instrument(channel):
    packets, wakes = {}, [0]*16
    enqueue, wake = channel.enqueue, channel.wake

    def track_enqueue(time, item):
        peer, kind, payload = item
        if kind in ("message", "need"):
            sender, _ = payload
            link = sender, peer
            packets[link] = packets.get(link, 0) | (1 if kind == "message" else 2)
        enqueue(time, item)

    def track_wake(site, time):
        wakes[site] += 1
        wake(site, time)

    channel.enqueue = track_enqueue
    channel.wake = track_wake
    return packets, wakes


def trace(schedule):
    patch = controller(schedule, "learned")
    world = varied_world(REFERENCE_SEED, "standard")
    tracked = [instrument(channel) for channel in patch.channels]
    edges = [(site, peer) for site, peers in enumerate(patch.channels[0].peers) for peer in peers]
    upright = 0
    rows = []
    for tick in range(EXTENDED_TICKS):
        sample = world.sense()
        angle = float(world.plant.state[2])
        previous = patch.motor.commands[-1]
        budgets = [channel.sensory_load_requested for channel in patch.channels]
        for packets, wakes in tracked:
            packets.clear()
            wakes[:] = [0]*len(wakes)
        force = patch.exchange(sample)
        target = patch.motor.commands[-1]
        world.advance(force)
        if tick < HORIZON:
            upright += int(abs(world.plant.state[2]) <= UPRIGHT_RADIANS)
        exited = bool(world.outside_balance_envelope())
        meshes = []
        for channel, (packets, wakes), before, sensor in zip(patch.channels, tracked, budgets,
                                                            (0, 12), strict=True):
            model = channel.sensory_feedback[sensor]
            meshes.append(dict(
                request=channel.force_target(), load=channel.sensory_load_requested-before,
                pending=sum(kind in ("message", "need") for batch in channel.batches.values()
                            for _, kind, _ in batch),
                coefficient=model.coefficient, forecast=model.relief, samples=model.samples,
                activity=channel.activity.copy(), reserve=channel.reserve.copy(),
                feedback=[max(0., ref-strain, channel.sensory_feedback[site].relief
                              if site in channel.sensory_feedback else 0.)
                          for site, (ref, strain) in enumerate(zip(channel.relief_baseline,
                                                                   channel.relief_previous, strict=True))],
                wakes=wakes.copy(),
                links=[(channel.gain[a][channel.peers[a].index(b)], channel.inbox[b][a][0],
                        packets.get((a, b), 0)) for a, b in edges],
            ))
        rows.append(dict(pivot=sample.pivot_pixel, tip=sample.tip_offset_pixel, angle=angle,
                         previous=previous, target=target, force=force, upright=upright,
                         exited=exited, meshes=meshes))
        if exited:
            break
    return edges, rows


def pack_values(fmt, *values):
    return pack(fmt, *(round(value) for value in values))


def packed_trace(edges, rows):
    data = bytearray()
    for row in rows:
        data.extend(pack_values("<hhhhhhBH", row["pivot"], row["tip"], degrees(row["angle"])*100,
                                row["previous"]*1000, row["target"]*1000, row["force"]*1000,
                                row["exited"], row["upright"]))
        for mesh in row["meshes"]:
            data.extend(pack_values("<hHHhHH", mesh["request"]*1000, mesh["load"]*1e6,
                                    mesh["pending"], mesh["coefficient"]*10000,
                                    mesh["forecast"]*10000, mesh["samples"]))
            for activity, reserve, feedback, wakes in zip(mesh["activity"], mesh["reserve"],
                                                           mesh["feedback"], mesh["wakes"], strict=True):
                data.extend(pack_values("<bBBB", activity*100, reserve*100, feedback*100, wakes))
            for gain, drive, flags in mesh["links"]:
                data.extend(pack_values("<BbB", gain*100, drive*100, flags))
    assert len(data) == len(rows)*(15+2*(12+16*4+len(edges)*3))
    return dict(count=len(rows), edges=edges, frames=b64encode(data).decode("ascii"))


def update_fragment(path, edges, rows):
    payload = json.dumps(packed_trace(edges, rows), separators=(",", ":"))
    fragment = path.read_text(encoding="utf-8")
    fragment, count = re.subn(r'(<script type="application/json" id="clef-trace">).*?(</script>)',
                              lambda match: match[1]+payload+match[2], fragment, flags=re.S)
    if count != 1:
        raise ValueError("expected one Clef trace placeholder")
    path.write_text(fragment, encoding="utf-8")


def write_gif(path, edges, rows):
    from PIL import Image, ImageDraw, ImageFont

    background, panel, ink = "#F5F8FB", "#FFFFFF", "#17323D"
    subdued, line, blue, amber, green = "#465D6A", "#CBD8DE", "#146B8F", "#AC6322", "#2F8476"
    fonts = {}
    for size, bold in ((30, True), (20, True), (17, True), (16, False), (14, False), (13, True)):
        font_path = Path("C:/Windows/Fonts") / ("segoeuib.ttf" if bold else "segoeui.ttf")
        fonts[size, bold] = (ImageFont.truetype(str(font_path), size) if font_path.exists()
                             else ImageFont.load_default(size=size))

    def render(row, index, recent):
        image = Image.new("RGB", (1080, 590), background)
        draw = ImageDraw.Draw(image)

        def label(x, y, value, size=16, bold=False, color=ink, anchor="lt"):
            draw.text((x, y), value, font=fonts[size, bold], fill=color, anchor=anchor)

        def block(bounds, fill=panel, outline=line, radius=10):
            draw.rounded_rectangle(bounds, radius, fill=fill, outline=outline)

        label(27, 21, "Clef · CartPole replay", 30, True)
        label(28, 63, "Learned action-effect feedback  /  arrival-driven  /  seed 138", 16, color=subdued)
        label(1051, 30, f"{index*.005:.3f} s   ·   {index+1}/{len(rows)}", 17, True, anchor="rt")
        block((26, 98, 350, 526))
        block((370, 98, 1054, 526))
        label(46, 116, "CartPole world", 20, True)
        label(390, 116, "Two local recurrent meshes", 20, True)

        pivot_x = 188+max(-2400, min(2400, row["pivot"]))*118/2400
        py, length = 292, 114
        draw.line((70, 319, 306, 319), fill=line, width=3)
        for x in (70, 188, 306):
            draw.line((x, 314, x, 324), fill=subdued, width=1)
        for tilt in (-.20944, 0, .20944):
            for step in range(1, 8):
                lo, hi = step/8, min(1, step/8+.06)
                draw.line((pivot_x+lo*length*sin(tilt), py-lo*length*cos(tilt),
                           pivot_x+hi*length*sin(tilt), py-hi*length*cos(tilt)), fill=line, width=1)
        tx, ty = pivot_x+length*sin(row["angle"]), py-length*cos(row["angle"])
        draw.line((pivot_x, py, tx, ty), fill=ink, width=5)
        draw.ellipse((tx-5, ty-5, tx+5, ty+5), fill=blue)
        block((pivot_x-24, py, pivot_x+24, py+24), "#EEF5F8", ink, 4)
        for wheel in (-13, 13):
            draw.ellipse((pivot_x+wheel-4, py+24-4, pivot_x+wheel+4, py+24+4), fill=ink)
        force = row["force"]
        if abs(force) > .02:
            end = pivot_x + 56*max(-1., min(1., force))
            draw.line((pivot_x, 338, end, 338), fill=blue, width=2)
            sign = 1 if force > 0 else -1
            draw.polygon((end, 338, end-sign*6, 334, end-sign*6, 342), fill=blue)
        for y, name, value in (
            (370, "Observed cart pivot", f'{row["pivot"]} px'),
            (399, "Observed pole-tip offset", f'{row["tip"]} px'),
            (428, "Pole angle", f'{degrees(row["angle"]):+.2f}°'),
            (457, "Applied force", f"{force:+.2f} N"),
            (486, "Within ±3° · first 3 s", f'{row["upright"]*.005:.3f} s'),
        ):
            label(46, y, name, 16, color=subdued)
            label(326, y, value, 17, True, anchor="rt")

        for i, mesh in enumerate(row["meshes"]):
            x0 = 421+324*i
            label(x0-12, 151, ("Cart history", "Pole history")[i], 17, True)
            label(x0-12, 173, f'Visual site {0 if i==0 else 12} · load {mesh["load"]:.4f}', 14, color=subdued)
            position = lambda site: (x0+(site%4)*66, 215+(site//4)*42)
            for edge, (a, b) in enumerate(edges):
                x, y = position(a)
                u, v = position(b)
                dx = 1 if u > x else -1 if u < x else 0
                dy = 1 if v > y else -1 if v < y else 0
                endpoints = (x+dx*16-dy*3, y+dy*13+dx*3, u-dx*16-dy*3, v-dy*13+dx*3)
                flags = 0
                for sample in recent:
                    flags |= sample["meshes"][i]["links"][edge][2]
                draw.line(endpoints, fill=blue if flags & 1 else amber if flags & 2 else line,
                          width=2 if flags else 1)
                if flags:
                    u, v = endpoints[2:]
                    draw.ellipse((u-2,v-2,u+2,v+2), fill=blue if flags & 1 else amber)
            for site, activity in enumerate(mesh["activity"]):
                x, y = position(site)
                tint = min(1., abs(activity))
                end = (153,192,208) if activity >= 0 else (215,175,197)
                fill = tuple(round(249*(1-tint)+c*tint) for c in end)
                block((x-15,y-13,x+15,y+13), fill, ink if mesh["wakes"][site] else line, 3)
                name = str(site)+("S" if site == (0,12)[i] else "M" if site == 7 else "")
                label(x,y-2,name,13,True,anchor="mm")
                draw.rectangle((x-10,y+8,x+10,y+9),fill=line)
                draw.rectangle((x-10,y+8,x-10+20*mesh["reserve"][site],y+9),fill=green)
            label(x0-12, 367, f'Site 7 request {mesh["request"]:+.2f} N', 17, True)
            label(x0-12, 392, f'Learned slope {mesh["coefficient"]:+.4f}', 14, color=subdued)
            label(x0-12, 413, f'Forecast relief {mesh["forecast"]:.3f} · {mesh["samples"]} samples', 14, color=subdued)

        draw.line((390, 440, 1034, 440), fill=line)
        label(390,454,f'Linear merge {row["target"]:+.2f} N',17,True)
        label(390,482,f'Previous queued target {row["previous"]:+.2f} N → applied {row["force"]:+.2f} N → next visual frame',16)
        label(28,548,"Activity packets",14,color=blue)
        label(152,548,"Relief packets",14,color=amber)
        label(267,548,"Reserve bars",14,color=green)
        label(389,548,"Motor copy to sensory estimates: 20 ms cart / 25 ms pole",14,color=subdued)
        if row["exited"]:
            label(1051, 64, f"Envelope exit at {(index+1)*.005:.3f} s", 16, color=amber, anchor="rt")
        elif index+1 >= HORIZON:
            label(1051, 64, "Three-second benchmark reached", 16, color=green, anchor="rt")
        return image.convert("P",palette=Image.Palette.ADAPTIVE)

    indices = sorted(set(range(0,len(rows),5)) | {len(rows)-1})
    frames = [render(rows[i],i,rows[max(0,i-4):i+1]) for i in indices]
    durations = [20*(b-a) for a,b in zip(indices,indices[1:])] + [1500]
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=durations, loop=0,
                   optimize=True, disposal=1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fragment", type=Path)
    parser.add_argument("--gif", type=Path)
    args = parser.parse_args()
    edges, rows = trace("arrival")
    if args.fragment:
        update_fragment(args.fragment, edges, rows)
    if args.gif:
        write_gif(args.gif, edges, rows)
    print(f"{len(rows)} frames · first-three-second tight band {rows[-1]['upright']*.005:.3f} s")
