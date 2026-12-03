from pathlib import Path
p = Path(__file__).with_name('m17_quad_density.py')
s = p.read_text(encoding='utf-8')
s = s.replace('PATH("up", up, "none", GOLD, 0, 4)', 'PATH("up", up, "none", GOLD, 1, 4)')
s = s.replace('PATH("down", down, "none", TEAL, 0, 4)', 'PATH("down", down, "none", TEAL, 1, 4)')
s = s.replace('PATH("cc", qpath(1, 0, 2, -2, 2), "none", BLUE, 0, 3.2)', 'PATH("cc", qpath(1, 0, 2, -2, 2), "none", BLUE, 0, 3.2)')
s = s.replace('E("cc", "dash", 3300, 1000, 0, 1), E("tc", "opacity", 3700, 400, 0, 1), E("cNote", "opacity", 3800, 400, 0, 1),',
              'E("cc", "dash", 3300, 1000, 0, 1), E("cc", "opacity", 3300, 400, 0, 1), E("tc", "opacity", 3700, 400, 0, 1), E("cNote", "opacity", 3800, 400, 0, 1),')
s = s.replace('PATH("bad", bad, "none", "#F18A8A", 0, 2.2)', 'PATH("bad", bad, "none", "#F18A8A", 1, 2.2)')
s = s.replace('PATH("p" + title, qpath(1, -0.8, 0, -2, 2, cx, 420, 26, 20), "none", col, 0, 2.6)',
              'PATH("p" + title, qpath(1, -0.8, 0, -2, 2, cx, 420, 26, 20), "none", col, 1, 2.6)')
p.write_text(s, encoding='utf-8')
print('fixed quad curves')
