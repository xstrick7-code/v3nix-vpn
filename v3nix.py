# V3NIX VPN: a modified version of Arman VPN (GPL-3.0)
import os, pathlib, sys
from PIL import Image
P = pathlib.Path
repo = os.environ['GITHUB_REPOSITORY']

def edit(path, old, new):
    p = P(path); t = p.read_text(encoding='utf-8')
    if old not in t:
        sys.exit(f'{path}: "{old}" not found (the upstream code changed)')
    p.write_text(t.replace(old, new), encoding='utf-8')

# 1) name
count = 0
for root in ('app/lib', 'app/android/app/src'):
    for p in P(root).rglob('*'):
        if p.suffix in ('.dart', '.arb', '.xml', '.kt'):
            t = p.read_text(encoding='utf-8')
            if 'Arman VPN' in t:
                p.write_text(t.replace('Arman VPN', 'V3NIX VPN'), encoding='utf-8')
                count += 1
print('renamed in', count, 'files')

# 2) package id: installs beside the original app
edit('app/android/app/build.gradle.kts',
     'applicationId = "com.arman.firefoxvpn"', 'applicationId = "com.v3nix.vpn"')

# 3) updates and source link: this repository, not the original
info = 'app/lib/app_info.dart'
edit(info, "'armanlife/arman-vpn-client'", f"'{repo}'")
edit(info, 'arman-org/update-manifests/main/arman-vpn-client/updates.json',
     f'{repo}/main/.github/updates.json')
edit(info, 'arman-org/update-manifests@main/arman-vpn-client/updates.json',
     f'{repo}@main/.github/updates.json')
edit('core/internal/update/update.go',
     'github.com/armanlife/arman-vpn-client/releases', f'github.com/{repo}/releases')

DART = r'''import 'dart:async';
import 'dart:math' as math;

import 'package:material_ui/material_ui.dart';

import '../core/models.dart';
import '../l10n/app_localizations.dart';
import 'format.dart';
import 'widgets.dart';

const _violet = Color(0xFFA855F7);

/// The world map behind the power button. It glides to the connected country.
class V3nixHero extends StatelessWidget {
  const V3nixHero({super.key, required this.code, required this.orb});
  final String code;
  final Widget orb;

  Offset? get _target {
    for (final entry in _places.split(';')) {
      final f = entry.split(',');
      if (f[0] == code.toUpperCase()) {
        return Offset(
          (double.parse(f[2]) + 180) / 2.5,
          (78 - double.parse(f[1])) / 2.5,
        );
      }
    }
    return null;
  }

  @override
  Widget build(BuildContext context) {
    final target = _target;
    final still = MediaQuery.of(context).disableAnimations;
    return SizedBox(
      height: 310,
      child: Stack(
        alignment: Alignment.bottomCenter,
        children: [
          Positioned.fill(
            child: ClipRect(
              child: TweenAnimationBuilder<Offset>(
                tween: Tween(end: target ?? const Offset(72, 22)),
                duration: Duration(milliseconds: still ? 0 : 1400),
                curve: Curves.easeInOutCubic,
                builder: (context, focus, _) => TweenAnimationBuilder<double>(
                  tween: Tween(end: target == null ? 1.0 : 1.9),
                  duration: Duration(milliseconds: still ? 0 : 1400),
                  curve: Curves.easeInOutCubic,
                  builder: (context, zoom, _) => CustomPaint(
                    painter: _MapPainter(focus, zoom),
                  ),
                ),
              ),
            ),
          ),
          if (target != null)
            Positioned(
              top: 0,
              left: 0,
              right: 0,
              child: Center(child: _Pin(key: ValueKey(code))),
            ),
          orb,
        ],
      ),
    );
  }
}

class _MapPainter extends CustomPainter {
  _MapPainter(this.focus, this.zoom);
  final Offset focus;
  final double zoom;

  @override
  void paint(Canvas canvas, Size size) {
    final cell = math.max(size.width / 144, 2.8) * zoom;
    // The focused place lands here, above the button.
    final anchor = Offset(size.width / 2, 70);
    final paint = Paint();
    for (var y = 0; y < _land.length; y++) {
      for (var x = 0; x < 144; x++) {
        if (_land[y][x] != '#') continue;
        final p = anchor + (Offset(x + 0.5, y + 0.5) - focus) * cell;
        if (p.dx < 0 || p.dy < 0 || p.dx > size.width || p.dy > size.height) {
          continue;
        }
        final edge = ((p.dx - size.width / 2).abs() / (size.width / 2))
            .clamp(0.0, 1.0);
        paint.color = _violet.withValues(alpha: 0.55 * (1 - edge * 0.7));
        canvas.drawCircle(p, cell * 0.32, paint);
      }
    }
  }

  @override
  bool shouldRepaint(_MapPainter old) =>
      old.focus != focus || old.zoom != zoom;
}

/// A red push pin that drops onto the country, with waves under it.
class _Pin extends StatefulWidget {
  const _Pin({super.key});
  @override
  State<_Pin> createState() => _PinState();
}

class _PinState extends State<_Pin> with TickerProviderStateMixin {
  late final _drop = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 2200),
  )..forward();
  late final _wave = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 1800),
  )..repeat();

  @override
  void dispose() {
    _drop.dispose();
    _wave.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final still = MediaQuery.of(context).disableAnimations;
    return RepaintBoundary(
      child: CustomPaint(
        size: const Size(80, 90),
        painter: _PinPainter(_drop, _wave, still),
      ),
    );
  }
}

class _PinPainter extends CustomPainter {
  _PinPainter(this.drop, this.wave, this.still)
    : super(repaint: Listenable.merge([drop, wave]));
  final Animation<double> drop;
  final Animation<double> wave;
  final bool still;

  @override
  void paint(Canvas canvas, Size size) {
    // The tip is at y = 70, the map's anchor. It waits for the map to arrive.
    const tip = Offset(40, 70);
    final t = still ? 1.0 : ((drop.value - 0.55) / 0.45).clamp(0.0, 1.0);
    if (t == 0) return;
    if (!still && t == 1) {
      for (final shift in [0.0, 0.5]) {
        final v = (wave.value + shift) % 1.0;
        canvas.drawOval(
          Rect.fromCenter(center: tip, width: 10 + 56 * v, height: 4 + 22 * v),
          Paint()
            ..style = PaintingStyle.stroke
            ..strokeWidth = 2
            ..color = const Color(0xFFD8B4FE).withValues(alpha: 1 - v),
        );
      }
    }
    final lift = Offset(0, -50 * (1 - Curves.bounceOut.transform(t)));
    canvas.drawOval(
      Rect.fromCenter(center: tip, width: 10, height: 4),
      Paint()..color = Colors.black54,
    );
    canvas.drawLine(
      tip + lift,
      tip + lift + const Offset(0, -20),
      Paint()
        ..color = const Color(0xFFD4D4D8)
        ..strokeWidth = 3
        ..strokeCap = StrokeCap.round,
    );
    final head = tip + lift + const Offset(0, -28);
    canvas.drawCircle(head, 11, Paint()..color = const Color(0xFFE23D3D));
    canvas.drawCircle(
      head + const Offset(-4, -4),
      3,
      Paint()..color = const Color(0xFFFF8A75),
    );
  }

  @override
  bool shouldRepaint(_PinPainter old) => old.still != still;
}

/// Connection time, download speed and upload speed.
class V3nixStats extends StatefulWidget {
  const V3nixStats({super.key, this.startedAt, this.traffic});
  final DateTime? startedAt;
  final Traffic? traffic;
  @override
  State<V3nixStats> createState() => _V3nixStatsState();
}

class _V3nixStatsState extends State<V3nixStats> {
  static DateTime? _seen;
  late final Timer _tick;

  @override
  void initState() {
    super.initState();
    _seen ??= DateTime.now();
    _tick = Timer.periodic(const Duration(seconds: 1), (_) => setState(() {}));
  }

  @override
  void dispose() {
    _tick.cancel();
    // Kept while the page is only rebuilt; a new connection has a new start.
    _seen = null;
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l = AppLocalizations.of(context);
    var d = DateTime.now().difference(widget.startedAt ?? _seen!);
    if (d.isNegative) d = Duration.zero;
    String two(int n) => n.toString().padLeft(2, '0');
    final time =
        '${two(d.inHours)}:${two(d.inMinutes % 60)}:${two(d.inSeconds % 60)}';
    Widget speed(IconData icon, String name, int rate) => Expanded(
      child: Container(
        padding: const EdgeInsets.symmetric(vertical: 8),
        decoration: BoxDecoration(
          color: const Color(0x22A855F7),
          borderRadius: BorderRadius.circular(16),
          border: Border.all(color: const Color(0x44A855F7)),
        ),
        child: Column(
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Icon(icon, size: 16, color: _violet),
                const SizedBox(width: 4),
                Text(name, style: const TextStyle(color: Color(0xFFB7A8CE))),
              ],
            ),
            Text(
              formatRate(rate),
              textDirection: TextDirection.ltr,
              style: const TextStyle(
                color: Colors.white,
                fontSize: 16,
                fontWeight: FontWeight.w700,
              ),
            ),
          ],
        ),
      ),
    );
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Column(
        children: [
          Text(
            time,
            textDirection: TextDirection.ltr,
            style: const TextStyle(
              color: Colors.white,
              fontSize: 22,
              fontWeight: FontWeight.w600,
              fontFeatures: [FontFeature.tabularFigures()],
            ),
          ),
          const SizedBox(height: 8),
          Row(
            children: [
              speed(
                Icons.arrow_downward_rounded,
                l.usageDown,
                widget.traffic?.downRate ?? 0,
              ),
              const SizedBox(width: 10),
              speed(
                Icons.arrow_upward_rounded,
                l.usageUp,
                widget.traffic?.upRate ?? 0,
              ),
            ],
          ),
        ],
      ),
    );
  }
}

const _land = [
  '.......................##...#...########....###################...................................##...........#####............................',
  '......................###.........#..............##############...............................#...........##########............................',
  '########################################################################.....................#.....#########################...#####............',
  '###############################################################################.......##########..#..#.....................................#....',
  '...##########################################################################........#..###.....................................................',
  '.......#################################...###.....#####.......##...........####.#####.########################################################.',
  '.....##############################......##.........###...................#####.#######################################################.#####...',
  '.......####.....##################.......###..#...........................#####..################################################...##..#.......',
  '........#..........##################....######.......................#....#.#..###############################################.......###.......',
  '....................###################.#########...................##.#...##.##################################################......##........',
  '.....................############################...................#.##.#######################################################......#.........',
  '.....................#.#######################...##....................#########################################################................',
  '......................#########################...#....................########################################################.................',
  '......................######################.#.........................####.#.#####....#######################################...#..............',
  '......................######################........................#####..#.#..###..#..####################################....................',
  '......................####################..........................####...#..#.#..####################################.#.#.....#...............',
  '.......................###################...........................##.####.......#####################################..##..##................',
  '........................#################............................#######..........##################################....###.................',
  '.........................##############.............................##########..###...###################################...#...................',
  '..........................########.....#............................#######################.#############################.......................',
  '..........................#.#####......##.........................##########################...#########################........................',
  '...........................#.####.................................####################.########....####################.#.......................',
  '..............................###...#...#........................######################.########....########.########...........................',
  '..............................####.##......#.....................######################.#######......#####...#####.#............................',
  '................................#####............................#######################.####........####.....#####.....#.......................',
  '...................................####..........................##########################...........##.......#####....#.......................',
  '.....................................##..........................########################.............##.......#.###............................',
  '......................................#.########...................#########################...........#.......#................................',
  '.........................................########..................#########################............#.......#.....#.........................',
  '.........................................##########........................################...................#.#....##.........................',
  '........................................############........................##############.....................###..###.........................',
  '........................................#############......................##############.......................##..###.#...##..................',
  '........................................################....................############.........................#...#..#.##.####...............',
  '.......................................###################...................##########...........................#............######...........',
  '........................................##################...................###########............................##.##.#....##.#.............',
  '.........................................################....................###########........................................................',
  '.........................................###############.....................###########...#................................###.................',
  '..........................................##############.....................###########..##..............................#####.##..............',
  '............................................############.....................##########..###.............................#########..............',
  '............................................############.....................#########...##...........................##############............',
  '............................................##########........................########...##..........................###############............',
  '............................................#########.........................#######................................################...........',
  '...........................................#########..........................#######.................................###############...........',
  '...........................................#########...........................#####..................................###############...........',
  '...........................................########............................####...................................####....#######...........',
  '...........................................######...............................................................................####.........#..',
  '..........................................#######................................................................................##...........#.',
  '..........................................#####..............................................................................................#..',
  '..........................................####....................................................................................#.........#...',
  '..........................................###.............................................................................................##....',
  '..........................................###...................................................................................................',
  '..........................................##....................................................................................................',
  '..........................................###...................................................................................................',
  '................................................................................................................................................',
];
const _places = 'AW,12,-70;AF,33,65;AO,-12,18;AI,18,-63;AX,60,20;AL,41,20;AD,42,2;AE,24,54;AR,-34,-64;AM,40,45;AS,-14,-170;AQ,-90,0;TF,-49,69;AG,17,-62;AU,-27,133;AT,47,13;AZ,40,48;BI,-4,30;BE,51,4;BJ,10,2;BF,13,-2;BD,24,90;BG,43,25;BH,26,51;BS,24,-76;BA,44,18;BL,18,-63;SH,-16,-6;BY,53,28;BZ,17,-89;BM,32,-65;BO,-17,-65;BQ,12,-68;BR,-10,-55;BB,13,-60;BN,4,115;BT,28,90;BV,-54,3;BW,-22,24;CF,7,21;CA,60,-95;CC,-12,97;CH,47,8;CL,-30,-71;CN,35,105;CI,8,-5;CM,6,12;CD,0,25;CG,-1,15;CK,-21,-160;CO,4,-72;KM,-12,44;CV,16,-24;CR,10,-84;CU,22,-80;CW,12,-69;CX,-10,106;KY,20,-80;CY,35,33;CZ,50,16;DE,51,9;DJ,12,43;DM,15,-61;DK,56,10;DO,19,-71;DZ,28,3;EC,-2,-78;EG,27,30;ER,15,39;EH,24,-13;ES,40,-4;EE,59,26;ET,8,38;FI,64,26;FJ,-18,175;FK,-52,-59;FR,46,2;FO,62,-7;FM,7,158;GA,-1,12;GB,54,-2;GE,42,44;GG,49,-3;GH,8,-2;GI,36,-5;GN,11,-10;GP,16,-62;GM,13,-17;GW,12,-15;GQ,2,10;GR,39,22;GD,12,-62;GL,72,-40;GT,16,-90;GF,4,-53;GU,13,145;GY,5,-59;HK,22,114;HM,-53,73;HN,15,-86;HR,45,16;HT,19,-72;HU,47,20;ID,-5,120;IM,54,-4;IN,20,77;IO,-6,72;IE,53,-8;IR,32,53;IQ,33,44;IS,65,-18;IL,31,35;IT,43,13;JM,18,-78;JE,49,-2;JO,31,36;JP,36,138;KZ,48,68;KE,1,38;KG,41,75;KH,13,105;KI,1,173;KN,17,-63;KR,37,128;XK,43,21;KW,30,46;LA,18,105;LB,34,36;LR,6,-10;LY,25,17;LC,14,-61;LI,47,10;LK,7,81;LS,-30,28;LT,56,24;LU,50,6;LV,57,25;MO,22,114;MF,18,-64;MA,32,-5;MC,44,7;MD,47,29;MG,-20,47;MV,3,73;MX,23,-102;MH,9,168;MK,42,22;ML,17,-4;MT,36,15;MM,22,98;ME,42,19;MN,46,105;MP,15,146;MZ,-18,35;MR,20,-12;MS,17,-62;MQ,15,-61;MU,-20,58;MW,-14,34;MY,2,112;YT,-13,45;NA,-22,17;NC,-22,166;NE,16,8;NF,-29,168;NG,10,8;NI,13,-85;NU,-19,-170;NL,52,6;NO,62,10;NP,28,84;NR,-1,167;NZ,-41,174;OM,21,57;PK,30,70;PA,9,-80;PN,-25,-130;PE,-10,-76;PH,13,122;PW,8,134;PG,-6,147;PL,52,20;PR,18,-66;KP,40,127;PT,40,-8;PY,-23,-58;PS,32,35;PF,-15,-140;QA,26,51;RE,-21,56;RO,46,25;RU,60,100;RW,-2,30;SA,25,45;SD,15,30;SN,14,-14;SG,1,104;GS,-54,-37;SJ,78,20;SB,-8,159;SL,8,-12;SV,14,-89;SM,44,12;SO,10,49;PM,47,-56;RS,44,21;SS,7,30;ST,1,7;SR,4,-56;SK,49,20;SI,46,15;SE,62,15;SZ,-26,32;SX,18,-63;SC,-5,56;SY,35,38;TC,22,-72;TD,15,19;TG,8,1;TH,15,100;TJ,39,71;TK,-9,-172;TM,40,60;TL,-9,126;TO,-20,-175;TT,11,-61;TN,34,9;TR,39,35;TV,-8,178;TW,24,121;TZ,-6,35;UG,1,32;UA,49,32;UM,19,167;UY,-33,-56;US,38,-97;UZ,41,64;VA,42,12;VC,13,-61;VE,8,-66;VG,18,-65;VI,18,-65;VN,16,108;VU,-16,167;WF,-13,-176;WS,-14,-172;YE,15,48;ZA,-29,24;ZM,-15,30;ZW,-20,30';
'''

# 4) icon from logo.png
res = P('app/android/app/src/main/res')
src = Image.open('logo.png').convert('RGBA')
for p in res.glob('mipmap-*/*.png'):
    n = Image.open(p).width
    if p.name == 'ic_launcher_background.png':
        img = Image.new('RGBA', (n, n), (0, 0, 0, 255))
    elif p.name == 'ic_launcher.png':
        img = src.resize((n, n), Image.LANCZOS)
    else:
        img = Image.new('RGBA', (n, n))
        m = round(n * .68)
        img.paste(src.resize((m, m), Image.LANCZOS), ((n - m) // 2,) * 2)
    img.save(p)
src.resize((256, 256), Image.LANCZOS).save('app/assets/logo.png')
banner = Image.new('RGBA', (320, 180), (0, 0, 0, 255))
banner.paste(src.resize((180, 180), Image.LANCZOS), (70, 0))
banner.save(res / 'drawable-xhdpi/banner.png')

# 5) purple and black, always dark
colors = 'app/lib/ui/widgets.dart'
for old, new in (('141B3D', '1B0B30'), ('070A18', '050308'), ('10D9A0', 'A855F7'),
                 ('7C83FF', '8B5CF6'), ('9AA3C7', 'B7A8CE')):
    edit(colors, f'Color(0xFF{old})', f'Color(0xFF{new})')
app = 'app/lib/ui/app.dart'
edit(app, '0xFF5B5BD6', '0xFF8B2CF5')
edit(app, '0xFF111218', '0xFF0B0612')
edit(app, '0xFF1A1B23', '0xFF170D26')
edit(app, '_theme(dark ? Brightness.dark : Brightness.light, locale)',
     '_theme(dark || !dark ? Brightness.dark : Brightness.light, locale)')

home = 'app/lib/ui/overview_page.dart'
edit(home, """base.brightness == Brightness.dark
        ? _HomePalette.night
        : _HomePalette.day;""", '_HomePalette.night;')
edit(home, 'second: Color(0xFF2EA8FF)', 'second: Color(0xFF6D28D9)')
edit(home, "import 'port_dialog.dart';", "import 'port_dialog.dart';\nimport 'v3nix.dart';")

# 6) no contour lines
t = P(home).read_text(encoding='utf-8')
a = t.index('            // Contour lines reaching past')
b = t.index('            Container(\n              width: area,', a)
t = t[:a] + t[b:]

# 7) map, pin, timer and speeds on the phone's home
head, phone = t[:t.index('class _PhoneHome ')], t[t.index('class _PhoneHome '):]
a = phone.index('              Center(\n                child: _PowerOrb(')
b = phone.index('              SizedBox(height: short ? 8 : 14),', a)
orb = phone[a:b].strip().rstrip(',')
orb = orb[orb.index('child: _PowerOrb(') + 7:orb.rindex(',\n')]
orb = orb.replace('scale: short ? 0.68 : 1,', 'scale: short ? 0.68 : 0.76,')
hero = ("              V3nixHero(\\n"
        "                code: connected ? place.flag : '',\\n"
        "                orb: " + orb + ",\\n"
        "              ),\\n").replace('\\n', chr(10))
phone = phone[:a] + hero + phone[b:]
mark = '              if (connected)\n                Wrap('
assert mark in phone
phone = phone.replace(mark, """              if (connected)
                V3nixStats(
                  startedAt: status.proxy?.startedAt,
                  traffic: status.traffic,
                ),
""" + mark, 1)
P(home).write_text(head + phone, encoding='utf-8')
P('app/lib/ui/v3nix.dart').write_text(DART, encoding='utf-8')
print('done')
