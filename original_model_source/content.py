"""Writes content.json (text, tables, figure captions) for render.js. Every result is read from the model's output files."""
import json, re, sys
import numpy as np
sys.path.insert(0, "/home/claude/jsa/final")
from Mitre_Joint_Contact_Model import ES, NUS, bare, gaps, published, rise, shell, straight
FD = "/home/claude/jsa/final/"
R, Q, Z = (json.load(open(f)) for f in (FD + "results_main.json", FD + "results_param.json", FD + "results_mesh.json"))
S = shell(); up, lo = bare(S); gc, gj = gaps(S); B = R["bare"]; G = lambda g, E=30: R["gap"]["%g|%g" % (E, g)]
f0, f1, f2, f3 = (lambda n: (lambda v: f"{v:.{n}f}".replace("-", "−")))(0), (lambda v: f"{v:.1f}".replace("-", "−")), (lambda v: f"{v:.2f}".replace("-", "−")), (lambda v: f"{v:.3f}".replace("-", "−"))
at = lambda g, E=30, key="max": float(np.interp(g, np.arange(31)/100, [G(i/100, E)[key] for i in range(31)]))
sgn = lambda v: ("+" if v > 0.05 else "−" if v < -0.05 else "") + f"{abs(v):.1f}"

# ---------------------------------------------------------------- references (Sage Vancouver), numbered in order of first use
REF = {
 "USBR": "US Bureau of Reclamation. *Welded steel penstocks*. Engineering Monograph No. 3. Washington, DC: US Government Printing Office, 1977.",
 "MOP79": "Bambei JH Jr (ed.). *Steel penstocks*. 2nd ed. ASCE Manuals and Reports on Engineering Practice No. 79. Reston, VA: American Society of Civil Engineers, 2012.",
 "GREEN": "Green AE and Emmerson WC. Stresses in a pipe with a discontinuous bend. *J Mech Phys Solids* 1961; 9: 91–104.",
 "OWEN": "Owen BS and Emmerson WC. Elastic stresses in single mitred bends. *J Mech Eng Sci* 1963; 5: 303–324.",
 "BOND": "Bond MP and Kitching R. Multi-mitred and single-mitred bends subjected to internal pressure. *Int J Mech Sci* 1971; 13: 471–488.",
 "RODA": "Rodabaugh EC. Review of data on mitre joints in piping to establish maximum angularity for fabrication of girth butt welds. *Weld Res Counc Bull* 1975; 208: 1–22.",
 "WOOD08": "Wood J. A review of literature for the structural assessment of mitred bends. *Int J Press Vessels Pip* 2008; 85: 275–294.",
 "WOOD07": "Wood J. Stresses in the vicinity of an unreinforced mitre intersection: an experimental and finite element comparison. *J Strain Anal Eng Des* 2007; 42: 325–335.",
 "FEIER": "Feier II, Leis BN, Zhu X-K, et al. Experimental strain measurements on large diameter mitered pipe joints. In: *Proceedings of the 8th international pipeline conference, volume 1*, Calgary, Canada, 27 September–1 October 2010, paper no. IPC2010-31583, pp.881–891. New York: ASME.",
 "ZHU": "Zhu X-K, Leis BN and Feier II. Stress analysis of miter joint in pipeline under internal pressure or in-plane bending loading. In: *ASME 2010 pressure vessels and piping conference, volume 6*, Bellevue, WA, USA, 18–22 July 2010, paper no. PVP2010-25268, pp.1011–1019. New York: ASME.",
 "YUDIN": "Yudin H, Orynyak I and Radchenko S. Galerkin boundary method for static analysis of single thin mitered bend. *Int J Mech Sci* 2024; 280: 109516.",
 "B313": "ASME B31.3-2022. *Process piping*.",
 "HS09": "Hachem FE and Schleiss AJ. The design of steel-lined pressure tunnels and shafts. *Int J Hydropower Dams* 2009; 16: 142–151.",
 "HS11": "Hachem FE and Schleiss AJ. A review of wave celerity in frictionless and axisymmetrical steel-lined pressure tunnels. *J Fluids Struct* 2011; 27: 311–328.",
 "PACH": "Pachoud AJ and Schleiss AJ. Stresses and displacements in steel-lined pressure tunnels and shafts in anisotropic rock under quasi-static internal water pressure. *Rock Mech Rock Eng* 2016; 49: 1263–1287.",
 "LECH": "Lechner A, Krüger K and Greiner R. Stress analysis in mitre bends embedded in rock – new derivation and extension of existing formulae for use in penstocks. *Steel Constr* 2013; 6: 271–279.",
 "LECHC": "Lechner A, Greiner R and Krueger K. Stress analysis in rock-embedded miter bends – new derivation and extension of existing formulae for the use in penstocks. In: Cerjak H, Enzinger N, Greiner R, et al. (eds) *High strength steels for hydropower plants: design concepts – pressure conduits*, Graz, Austria, September 2013.",
 "SU": "Su K, Zhu H-Z, Shi Y-A, et al. Loads bearing mechanism of steel bifurcation combined with concrete anchor block. *Eng Struct* 2019; 194: 251–261.",
 "MA": "Ma Z, Shi C-Z and Wu H-G. Numerical cracking analysis of steel-lined reinforced concrete penstock based on cohesive crack model. *Structures* 2021; 34: 4694–4703.",
 "TIMO": "Timoshenko S and Woinowsky-Krieger S. *Theory of plates and shells*. 2nd ed. New York: McGraw-Hill, 1959.",
 "JOHN": "Johnson KL. *Contact mechanics*. Cambridge: Cambridge University Press, 1985.",
 "BIOT": "Biot MA. Bending of an infinite beam on an elastic foundation. *J Appl Mech* 1937; 4: A1–A7.",
 "SKFEM": "Gustafsson T and McBain GD. scikit-fem: a Python package for finite element assembly. *J Open Source Softw* 2020; 5: 2369.",
 "KIKU": "Kikuchi N and Oden JT. *Contact problems in elasticity*. Philadelphia, PA: Society for Industrial and Applied Mathematics, 1988.",
 "EC2": "EN 1992-1-1:2004. *Eurocode 2: design of concrete structures – part 1-1: general rules and rules for buildings*.",
}
order = []
def cite(m):
    n = []
    for k in m.group(1).split(","):
        k = k.strip()
        if k not in REF: raise KeyError(k)
        if k not in order: order.append(k)
        n.append(order.index(k) + 1)
    n = sorted(n); out, i = [], 0
    while i < len(n):
        j = i
        while j + 1 < len(n) and n[j + 1] == n[j] + 1: j += 1
        out.append(str(n[i]) if j == i else (f"{n[i]},{n[j]}" if j == i + 1 else f"{n[i]}–{n[j]}")); i = j + 1
    return "^{" + ",".join(out) + "}"

EQTEX = {1: '$q(\\varphi)=2N_x\\,\\sin\\left(\\frac{\\theta}{2}\\right)\\cos\\varphi\\ ,\\qquad N_x=\\frac{pa^2}{2r_\\mathrm{m}}$', 2: '$\\sigma_\\mathrm{j}=\\frac{p\\,r_\\mathrm{m}}{t}\\left[1\\pm\\frac{\\beta N_x}{p}\\,\\sin\\left(\\frac{\\theta}{2}\\right)\\right],\\qquad \\beta^4=\\frac{3(1-\\nu^2)}{r_\\mathrm{m}^2\\,t^2}$', 3: '$k=\\frac{E_\\mathrm{c}}{r_\\mathrm{m}\\left[\\,(c^2+b^2)/(c^2-b^2)+\\nu_\\mathrm{c}\\right]}\\ ,\\qquad K_\\mathrm{s}=\\frac{Et}{r_\\mathrm{m}^2}$', 4: '$w=\\frac{p_\\mathrm{e}+k\\,g_0}{K_\\mathrm{s}+k}\\ \\ \\mathrm{for}\\ g_0\\leq g_\\mathrm{c}\\ ,\\qquad w=\\frac{p_\\mathrm{e}}{K_\\mathrm{s}}\\ \\ \\mathrm{for}\\ g_0>g_\\mathrm{c}$', 5: '$\\sigma_\\theta=\\frac{Ew}{r_\\mathrm{m}}+\\frac{\\nu N_x}{t}$', 6: '$g_\\mathrm{c}=\\frac{p_\\mathrm{e}}{K_\\mathrm{s}}=\\varepsilon_\\theta\\,r_\\mathrm{m}$', 7: '$g_\\mathrm{j}=g_\\mathrm{c}+\\frac{q_0\\,\\beta}{2K_\\mathrm{s}}\\ ,\\qquad q_0=2N_x\\,\\sin\\left(\\frac{\\theta}{2}\\right)$', 8: '$\\Delta\\sigma_\\mathrm{c}=\\frac{E\\,q_0}{\\pi\\,r_\\mathrm{m}}\\int_0^{\\infty}\\frac{\\mathrm{d}\\xi}{D\\xi^4+K_\\mathrm{s}+k+E_\\mathrm{c}\\xi\\,/\\,[2(1-\\nu_\\mathrm{c}^2)]}\\ ,\\qquad D=\\frac{Et^3}{12(1-\\nu^2)}$', 9: '$\\sigma_\\mathrm{max}=\\frac{Ew}{r_\\mathrm{m}}+\\frac{\\nu N_x}{t}+\\Delta\\sigma_\\mathrm{c}\\ ,\\qquad g_0\\leq 0.9\\,g_\\mathrm{c}$'}
blocks = []
def add(t, x=None, **k):
    if t == "eq": k["tex"] = EQTEX[k["n"]]
    blocks.append({"t": t, **({"x": x} if x is not None else {}), **k})
P = lambda x, **k: add("p", " ".join(x.split()), **k)
H1, H2 = (lambda x, **k: add("h1", x, **k)), (lambda x: add("h2", x))

# ---------------------------------------------------------------- derived numbers used in the text
K = up/S["ref"]; pk0 = G(0)["max"]; ratio = B["max"]/G(0)["max"]
slope = (G(.2)["max"] - G(0)["max"])/.2/100                                      # MPa per 0.01 mm
r_all = [(G(i/100)["max"]/G(i/100)["straight"] - 1)*100 for i in range(23)]
err = lambda f, g, E: 100*(f/G(g, E)["max"] - 1)
E9 = lambda s, g: straight(s, g) + rise(s)
SE = {E: shell(Ec=E*1e3) for E in (30, 10, 2.5)}
pub = {(E, g): 100*(published(SE[E], g)/G(g, E)["max"] - 1) for E in SE for g in (0, .1, .2)}
bars = ES*1.5708/(600*S["r"]); wb = S["pe"]/(S["Ks"] + bars); after = ES*wb/S["r"] + NUS*S["Nx"]/S["t"] + ES*S["q"]*S["beta"]/(2*S["Ks"])/S["r"]*(1 + bars/S["Ks"])**-.75
surf_h, surf_a = S["ref"]*(1 + .993*np.sqrt(S["r"]/12)*np.tan(np.radians(2.25))), S["ref"]*(.5 + 1.167*np.sqrt(S["r"]/12)*np.tan(np.radians(2.25)))
g25, g30 = .25e-3*S["r"], .30e-3*S["r"]
dT = gc/S["r"]/12e-6
bare_err = lambda ths: max(abs(100*(bare(shell(theta=th, t=t))[0]/Q["bare"]["%g|%g" % (t, th)]["max"] - 1)) for t in (6, 12, 18) for th in ths)

# Table 4 rows: model and equation (9) at 0, 0.5 and 0.9 of the critical gap
def t4(name, s, m): c = gaps(s)[0]; f = [E9(s, e*c) for e in (0, .5, .9)]; e = [100*(a/b - 1) for a, b in zip(f, m)]; p = [100*(published(s, x*c)/b - 1) for x, b in zip((0, .5, .9), m)]; return [name, f3(c)] + [f1(v) for v in m] + [sgn(v) for v in e] + [sgn(p[0])], e, p
rows4, errs, perr = [], [], []
def row(name, s, m): r, e, p = t4(name, s, m); rows4.append(r); errs.extend(e); perr.extend(p)
qc = lambda th, t, c: [Q["contact"]["%g|%g|%g" % (th, t, c)][e]["max"] for e in ("0", "0.5", "0.9")]
mm = lambda E: [at(e*gc, E) for e in (0, .5, .9)]
row("Reference joint", shell(), mm(30))
for th in (2, 7.5, 10, 15): row(f"Angle {th:g}°", shell(theta=th), qc(th, 12, 1.5))
for t in (6, 18): row(f"Wall {t} mm", shell(t=t), qc(4.5, t, 1.5))
for E in (10, 2.5): row(f"Concrete {E:g} GPa", SE[E], mm(E))
for c in (1, 2): row(f"Block radius {c:.1f} m", shell(c=1e3*c), qc(4.5, 12, c))
NUM = dict(errs=(min(errs), max(errs)), perr=(min(perr), max(perr)))

# ================================================================= the paper
TITLE = "Hoop stress at a shallow mitred penstock joint: bare pipe, concrete encasement and the interface gap"
add("title", TITLE)
add("authors", "**Ashish Gautam**^{1} and **Sandesh Acharya**^{2}")
add("small", "^{1} Independent Researcher, [[city and country to be added]]")
add("small", "^{2} Department of Mechanical and Aerospace Engineering, Pulchowk Campus, Institute of Engineering, Tribhuvan University, Lalitpur, Nepal", after=140)
add("small", "**Corresponding author:** Ashish Gautam, Independent Researcher. Email: gautamashish799@gmail.com", after=140)
add("small", "**Use of artificial intelligence:** Claude Opus 5.6 (Anthropic) wrote the solid model and ran it first, derived and evaluated the equations, drew the figures, searched the literature and drafted the text. The solid-model results reported here come from the first author’s runs of the same script. The details are given under ‘Use of artificial intelligence’ in the Methods section.", after=200)

H1("Abstract")
P(f"""Penstocks change direction at mitred joints that are often buried in concrete anchor blocks, yet the joint is usually checked as a bare pipe. This paper
compares the two states for one shallow joint: a 4.5° mitre in a steel pipe of 1,000 mm bore and 12 mm wall at 2.60 MPa. A three-dimensional model with frictionless, one-sided contact
treats the concrete as an elastic solid and follows the initial gap at the interface from zero to full separation. The bare joint reaches {f1(B["max"])} MPa, {f0(100*(K-1))}% above the
straight pipe, in agreement with classical mitre theory and a separate shell model. In uncracked concrete with no gap the peak falls to {f1(pk0)} MPa and the extra stress at the joint almost
vanishes. The benefit shrinks in proportion to the gap and ends at {f2(gc)} mm, or {f2(1e3*gc/S["r"])}‰ of the radius. This limit is the free hoop strain of the pipe and does not depend on the stiffness
of the concrete. A published formula that replaces the surroundings by springs agrees with the model within 2% for soft support but is {f0(-pub[30,.2])}% to {f0(-pub[30,0])}% low in 30 GPa concrete. Adding
the lateral contraction caused by the thrust and the local stiffness of a solid corrects it. Unless the gap is controlled, the bare-pipe stress remains the safe design value.""")
add("p", "**Keywords:** Mitred bend, penstock, anchor block, concrete encasement, interface gap, unilateral contact, hoop stress, finite element analysis")

H1("Introduction")
P("""Steel penstocks follow the ground. Where the line changes direction, the pipe is usually cut and welded at an angle, and US practice recommends 5° to 10° of deflection at each cut.{{USBR}} A small
change of direction needs only one such mitred joint. The same points need an anchor block to hold the thrust,{{MOP79}} so the joint is often cast into concrete. It is then both a stress raiser and an encased
detail, but the two are seldom treated together.""")
P("""The bare joint is well understood. Green and Emmerson derived the elastic stresses in a pipe with a discontinuous bend,{{GREEN}} and photoelastic tests by Owen and Emmerson supported the theory at small
angles.{{OWEN}} Bond and Kitching extended the analysis to multiple mitres.{{BOND}} Rodabaugh reviewed the data to set the largest angle allowed at a girth weld,{{RODA}} and Wood reviewed the later work{{WOOD08}}
and reported strain measurements near a 90° mitre in this journal.{{WOOD07}} Feier et al. tested six gas-pipe joints with angles from 0° to 8°. The peak stress grew in proportion to the angle and lay on the
outer surface at the inside of the bend.{{FEIER}} Zhu et al.{{ZHU}} and Yudin et al.{{YUDIN}} have since refined the theory, and ASME B31.3 uses it for design.{{B313}}""")
P("""Encased pipes are well understood when they are straight. The steel and its surroundings share the internal pressure as concentric rings,{{HS11,PACH}} once the pipe has expanded across the initial gap left by
shrinkage and cooling. Cooling alone typically leaves a gap of about 0.25‰ of the radius,{{HS09}} and design values run from 0.3‰ to 1.0‰.{{LECHC}} The US Bureau of Reclamation accepts that concrete may carry part
of the pressure but generally designs the steel for all of it.{{USBR}} Finite element studies have followed the gap at a bifurcation in an anchor block{{SU}} and the cracking of concrete around straight
penstocks.{{MA}}""")
P("""We found one study that joins the two subjects. Lechner et al. extended the classical mitre equations to bends embedded in rock.{{LECH,LECHC}} They replaced the rock by radial springs of equal stiffness around
the pipe, added these to the hoop stiffness of the steel, and let the initial gap raise the share of the pressure that the steel carries. The formulas matched shell finite element results within 4%, provided that the pipe
did not lift off its support at any point. The support in those analyses was the same set of springs, acting in compression only. Two questions remain. Independent springs cannot show how a solid block responds to a load
as narrow as the one at a mitre. And loss of contact, which the formulas exclude, is what a gap produces.""")
P("""This paper answers both for a shallow joint taken from a hydropower penstock in Nepal. The same joint is analysed bare and inside a concrete block. The block is an elastic solid, contact is one-sided, and the gap
runs from zero to full separation. The aims are to find how much of the mitre stress survives in concrete, to find the gap at which the concrete stops helping, and to test and correct the published formula.""")

H1("Methods")
H2("The joint")
P("""Two straight legs with a 1,000 mm bore and a 12 mm wall meet at one joint line, with no curved section (Figure 1, Table 1). The deflection angle, scaled from the computer-aided design model, is 4.5°. The pressure of
2.60 MPa equals a static head of 265 m of water. The bend is cast into concrete, but the size of the block, the grade of its concrete and the gap at the interface were not available. They are varied here over a realistic range.
The results therefore describe this type of joint and are not a check of the one on site.""")
add("fig", file=FD+"Figure_1.png", name="Figure 1", w=602, h=255, alt="Section through the mitred joint in a concrete block, and cross-section with the gap",
    cap="**Figure 1.** The joint: (a) section in the plane of the bend and (b) cross-section away from the joint. Not to scale; the angle, wall and gap are exaggerated. The bare case has the same pipe and loads without the block. Drawn by an AI-written script.")
add("table", cap="**Table 1.** Data for the reference joint and the ranges studied.", w=[4300, 2300, 2426], al=["l", "c", "c"],
    head=["Quantity", "Reference value", "Range studied"],
    rows=[["Bore radius *a*; wall *t* (mm)", "500; 12", "*t* = 6 to 18"], ["Middle-surface and outer radius *r*_{m}, *b* (mm)", "506; 512", "–"], ["Deflection angle *θ*", "4.5°", "2° to 20°"],
          ["Length of each leg along its axis (m)", "2.0", "–"], ["Internal pressure *p* (MPa)", "2.60", "–"], ["End thrust in the steel (MN)", "*p*π*a*^{2} = 2.04", "0 to 2.04"],
          ["Steel: modulus *E* (GPa), Poisson’s ratio *ν*", "200; 0.30", "–"], ["Concrete: modulus *E*_{c} (GPa), Poisson’s ratio *ν*_{c}", "30; 0.20^{a}", "*E*_{c} = 1 to 40"],
          ["Block: radius *c*, length each side of the joint (m)", "1.5; 1.5^{a}", "*c* = 1.0 to 2.0; 1.0 to 1.5"], ["Initial gap *g*_{0} (mm)", "0^{a}", "0 to 0.30"]],
    note="^{a} Assumed value. Properties of the block were not available.")
H2("Shell theory for the bare joint")
P("""Each leg carries an axial force *N*_{x} per unit length. The directions of the two legs differ by *θ*, which leaves a ring load in the plane of the bend""", kn=True)
add("eq", n=1, m=[["q(φ) = 2", ["sub", "N", "x"], " sin", ["paren", ["frac", "θ", "2"]], " cos ", "φ ,     ", ["sub", "N", "x"], " = ", ["frac", ["p", ["sup", "a", "2"]], ["2", ["sub", "r", "m"]]]]])
P("""It pushes the wall outwards at the inside of the bend (*φ* = 0) and inwards at the outside (*φ* = 180°). The wall resists through its hoop stiffness, as a long cylinder under a ring load does,{{TIMO}} and the hoop
stress at the two points is""", kn=True)
add("eq", n=2, m=[[["sub", "σ", "j"], " = ", ["frac", ["p", ["sub", "r", "m"]], "t"], ["brack", ["1 ± ", ["frac", ["β", ["sub", "N", "x"]], "p"], " sin", ["paren", ["frac", "θ", "2"]]]], " ,     ", ["sup", "β", "4"], " = ",
                   ["frac", ["3(1 − ", ["sup", "ν", "2"], ")"], [["subsup", "r", "m", "2"], ["sup", "t", "2"]]]]])
P("""With *N*_{x} ≈ *pr*_{m}/2 and *ν* = 0.3 the second term becomes 0.643(*r*_{m}/*t*)^{1/2} sin(*θ*/2). This is the classical result.{{GREEN}} ASME B31.3 has the same coefficient, with the tangent in place of the
sine.{{B313}}""")
H2("Shell theory for the encased joint")
P("""Away from the joint, the steel ring and the concrete share the pressure. The block is taken as a thick cylinder with free ends. Its stiffness *k* and that of the steel ring *K*_{s}, both per unit area of the middle
surface, are""", kn=True)
add("eq", n=3, m=[["k = ", ["frac", ["sub", "E", "c"], [["sub", "r", "m"], ["brack", [["frac", [["sup", "c", "2"], " + ", ["sup", "b", "2"]], [["sup", "c", "2"], " − ", ["sup", "b", "2"]]], " + ", ["sub", "ν", "c"]]]]], " ,     ",
                   ["sub", "K", "s"], " = ", ["frac", "Et", ["subsup", "r", "m", "2"]]]])
P("""The thrust makes the pipe contract sideways, so that only the pressure *p*_{e} = *p* − *νN*_{x}/*r*_{m} is left to expand it. The wall first closes the gap *g*_{0} on its own and then moves together with the
concrete. Its radial movement *w* and hoop stress are""", kn=True)
add("eq", n=4, m=[["w = ", ["frac", [["sub", "p", "e"], " + k", ["sub", "g", "0"]], [["sub", "K", "s"], " + k"]], "   for  ", ["sub", "g", "0"], " ≤ ", ["sub", "g", "c"], " ,     w = ", ["frac", ["sub", "p", "e"], ["sub", "K", "s"]],
                   "   for  ", ["sub", "g", "0"], " > ", ["sub", "g", "c"]]])
add("eq", n=5, m=[[["sub", "σ", "θ"], " = ", ["frac", "Ew", ["sub", "r", "m"]], " + ", ["frac", ["ν", ["sub", "N", "x"]], "t"]]])
P("""The critical gap *g*_{c} is the one that the straight pipe can only just close:""", kn=True)
add("eq", n=6, m=[[["sub", "g", "c"], " = ", ["frac", ["sub", "p", "e"], ["sub", "K", "s"]], " = ", ["sub", "ε", "θ"], ["sub", "r", "m"]]])
P("""where *ε*_{θ} is the hoop strain of the bare straight pipe. At the inside of the joint the bare wall moves out further than this, so that point stays in touch up to a larger gap""", kn=True)
add("eq", n=7, m=[[["sub", "g", "j"], " = ", ["sub", "g", "c"], " + ", ["frac", [["sub", "q", "0"], "β"], ["2", ["sub", "K", "s"]]], " ,     ", ["sub", "q", "0"], " = 2", ["sub", "N", "x"], " sin", ["paren", ["frac", "θ", "2"]]]])
P(f"""While the pipe bears on the concrete, wall and concrete carry the ring load together. This load is narrow: the bending length 1/*β* of the wall is {f0(1/S["beta"])} mm, against a radius of 506 mm. Under a pressure that varies along the
pipe as cos *ξx*, an elastic half-space acts as a spring of stiffness *E*_{{c}}*ξ*/[2(1 − *ν*_{{c}}^{{2}})].{{{{JOHN}}}} Adding this to *k* gives a support that is right for both very long and very short waves. Summing over all waves, as Biot did
for a beam on an elastic solid,{{{{BIOT}}}} gives the local rise in hoop stress at the inside of the joint""", kn=True)
add("eq", n=8, m=[["Δ", ["sub", "σ", "c"], " = ", ["frac", ["E", ["sub", "q", "0"]], ["π", ["sub", "r", "m"]]], ["int", "0", "∞", [["frac", "dξ", ["D", ["sup", "ξ", "4"], " + ", ["sub", "K", "s"], " + k + ", ["sub", "E", "c"], "ξ / ", ["brack", ["2(1 − ", ["subsup", "ν", "c", "2"], ")"]]]]]],
                   " ,     D = ", ["frac", ["E", ["sup", "t", "3"]], ["12(1 − ", ["sup", "ν", "2"], ")"]]]])
P("The peak hoop stress in the encased steel is then", kn=True)
add("eq", n=9, m=[[["sub", "σ", "max"], " = ", ["frac", "Ew", ["sub", "r", "m"]], " + ", ["frac", ["ν", ["sub", "N", "x"]], "t"], " + Δ", ["sub", "σ", "c"], " ,     ", ["sub", "g", "0"], " ≤ 0.9", ["sub", "g", "c"]]])
P("""and equation (2) is used for larger gaps. The results show why the limit is 0.9*g*_{c}.""")
P("""Without its last term, equation (8) describes a bed of springs, and the rise is (1 + *k*/*K*_{s})^{−3/4} times that of the bare joint. This is the form given by Lechner et al.{{LECHC}} Their pressure sharing also has no
term for the thrust, which amounts to setting *p*_{e} = *p* and dropping the last term of equation (5). Their equations (1) to (4), (16) and (19) are evaluated here with *k* as the stiffness of the support and a leg length of 1.5 m.""")
H2("Solid model")
P(f"""Both states were analysed with one three-dimensional, linear elastic model built on the finite element library scikit-fem, version 12.0.2, in Python.{{{{SKFEM}}}} The plane of the joint and the plane of the bend are planes of symmetry, so half of one leg is
modelled. Steel and concrete are meshed with 27-node hexahedra whose nodes coincide at the interface. The reference mesh has {R["dofs"]["steel"]:,} degrees of freedom in the steel, {R["dofs"]["concrete"]:,} in the concrete and {R["nodes"]:,} pairs of
interface nodes, and its smallest elements are 4 mm long at the joint. The bore pressure is scaled by *r*_{{m}}/*a* (1.2%), so that the hoop force equals that of a shell loaded on its middle surface. The closed-end thrust acts on the end of the leg,
outside the block. One point at the far end of the pipe and one point on the outer surface of the block are held sideways; they only prevent free movement.""")
P("""Contact is frictionless and one-sided: the concrete can push on the pipe but cannot pull it. The flexibility of each body is condensed to the interface, which leaves a linear complementarity problem in the contact
forces.{{KIKU}} An active-set iteration solves it and stops when no node is in tension and no gap is negative. Friction is left out because its effect depends on the order of loading; Lechner et al. advise the
same.{{LECHC}} Two further cases bound its influence. One has no thrust in the steel. In the other, steel and concrete are fully bonded.""")
mx = max(abs(Z[a][k]["max"] - Z["fine"][k]["max"]) for a in Z for k in ("bare", "0", "0.1", "0.2", "0.25"))
spread = {k: max(z[k]["max"] for z in Z.values()) - min(z[k]["max"] for z in Z.values()) for k in ("bare", "0", "0.1", "0.2", "0.25")}
fine = Z["finest"]
P(f"""Stresses are extrapolated from the integration points, averaged at the nodes and read at mid-wall in the axes of the leg unless stated otherwise. The reference mesh has one quadratic element through the wall. Four meshes were compared, from {sum(Z["coarse"]["dofs"].values()):,} to
{max(sum(z["dofs"].values()) for z in Z.values()):,} degrees of freedom; the finest has two elements through the wall. For the bare joint and for gaps of 0, 0.1, 0.2 and 0.25 mm, the peak hoop stress stayed within {f1(mx)} MPa of the reference mesh.
The spread over all four meshes was at most {f1(spread["bare"])} MPa, except at a gap of 0.25 mm, where it was {f1(spread["0.25"])} MPa. For a straight pipe in the block, the model matches equations (3)
to (5) within 1% at every gap.""")
H2("ANSYS models")
P("""The second author modelled the bare joint separately in ANSYS Mechanical 2024 R1. That model has both legs, with one end fixed, and carries the pressure and thrust of Table 1 on middle-surface shell elements of
nominally 25 mm, refined to 4 mm at the joint. [[S. Acharya to confirm the element type and mesh of the final run.]] It does not include the concrete. Straight pipes with walls of 6, 10 and
12 mm were also modelled as solid cylinders, with and without end thrust, on a mesh of nominally 25 mm.""")
H2("Use of artificial intelligence")
P("""Claude Opus 5.6 (Anthropic), used through the Claude app in December 2026, wrote the solid model, ran it first, and derived and evaluated the equations. It also drew the figures, searched the literature and drafted the text. The
authors set the problem and supplied the geometry, loads and ANSYS results. The first author then ran all the solid-model calculations reported here in Google Colab with the same script, and the tables and figures are built from those runs. Both sets of runs give the same values to every digit
reported. This shows that the results can be reproduced; it is not an independent check of the model. The AI output was checked against closed-form theory, the ANSYS results and a published formula, as reported below. The encased results have not yet been
repeated in a second finite element program. The scripts and result files are supplied as supplementary material, so that every result of the solid model and the equations can be reproduced. The ANSYS values come from the second author’s own files. [[Both authors to confirm before submission: both authors have read and checked the text,
equations, code and results, and take full responsibility for them.]]""")

H1("Results")
H2("Bare joint")
sp = {6: 216.69, 10: 130.01, 12: 108.38}                                          # ANSYS straight pipes, reported mean hoop stress at 2.60 MPa
dev = max(abs(100*(v/(2.6*500/t) - 1)) for t, v in sp.items())
P(f"""The ANSYS straight pipes check the loading first. At 2.60 MPa their mean hoop stress is {f1(sp[6])}, {f1(sp[10])} and {f1(sp[12])} MPa for walls of 6, 10 and 12 mm, within {f2(np.ceil(100*dev)/100)}% of the thick-cylinder mean *pa*/*t*, and thrust does not change it.""")
P(f"""Equation (2), the solid model and the ANSYS shell model agree on the peak within {f1(100*(B["max"]/up - 1))}% and on the minimum within {f1(100*(lo/B["min"] - 1))}% (Table 2, Figure 2(a)). On the finest mesh the peak is {f1(fine["bare"]["max"])} MPa, {f1(100*(fine["bare"]["max"]/up - 1))}% above equation (2). The peak is {f0(100*(B["max"]/S["ref"]-1))}% above the straight pipe. The disturbance dies
out within about {f0(np.pi/S["beta"])} mm of the joint. It is caused by the thrust and not by the pressure: without thrust, the ANSYS model reports hoop stresses between 109.3 and 110.1 MPa.""")
an = (127.2, 91.916, 109.66)
add("table", cap="**Table 2.** Mid-wall hoop stress of the bare joint with full thrust (MPa).", w=[3626, 1800, 1800, 1800], head=["Location", "Equation (2)", "Solid model", "ANSYS shell"],
    rows=[["Inside of the joint (peak)", f1(up), f1(B["max"]), f1(an[0])], ["Outside of the joint (minimum)", f1(lo), f1(B["min"]), f1(an[1])], ["Straight pipe^{a}", f1(S["ref"]), f1(B["straight"]), f1(an[2])],
          ["Peak divided by straight pipe", f3(K), f3(B["max"]/B["straight"]), f3(an[0]/an[2])]], note="^{a} For the ANSYS model, the reported mean.")
P(f"""The largest stresses in the wall are on its outer surface at the inside of the joint: {f0(B["surf"]["outer"]["hoop"])} MPa hoop and {f0(B["surf"]["outer"]["axial"])} MPa axial in the solid model, against {f0(surf_h)} and {f0(surf_a)} MPa from the classical surface
formulas.{{{{LECHC}}}} These values depend more on the mesh than those at mid-wall: the finest mesh gives {f0(fine["surf"]["outer"]["hoop"])} and {f0(fine["surf"]["outer"]["axial"])} MPa. Strain-gauge tests found the peak in the same place.{{{{FEIER}}}} Equation (2) holds within {f1(bare_err((2,4.5,7.5,10)) + .049)}% up to 10° and within {f1(bare_err((15,)) + .049)}% at 15° for walls of 6 to 18 mm (Figure 2(b)).""")
add("fig", file=FD+"Figure_2.png", name="Figure 2", w=602, h=273, alt="Hoop stress along the bare pipe, and stress factor against deflection angle",
    cap="**Figure 2.** The bare joint: (a) mid-wall hoop stress along the pipe and (b) peak hoop stress divided by that of the straight pipe, for three wall thicknesses. Plotted by an AI-written script.")
H2("Concrete in full contact")
P(f"""In uncracked 30 GPa concrete with no gap, the peak hoop stress falls from {f1(B["max"])} to {f1(pk0)} MPa (Table 3). The joint almost disappears from the stress field. The peak is {f0(100*(G(0)["max"]/G(0)["straight"]-1))}% above the straight part
instead of {f0(100*(B["max"]/B["straight"]-1))}%, and the difference between the inside and the outside of the joint falls from {f0(B["inside"]-B["outside"])} MPa to less than 1 MPa (Figure 3). The ring load now passes into the concrete close to the joint (Figure 4).""")
T0, T1, T2, BD = R["thrust"]["0"], R["thrust"]["0.1"], R["thrust"]["0.2"], R["bonded"]["1"]
P(f"""Full thrust without friction gives the highest hoop stress. With no thrust in the steel the peak is {f1(T0["max"])} MPa. With full bond it is {f1(BD["max"])} MPa, because the concrete then takes most of the thrust: the axial stress in the straight part
of the steel drops from {f0(G(0)["axial"])} to {f0(BD["axial"])} MPa.""")
def r3(name, r): return [name, f1(r["straight"]), f1(r["max"]), f2(r["max"]/r["straight"]), f1(r["vm"]), f0(100*r["max"]/B["max"])]
add("table", cap="**Table 3.** Mid-wall stresses in the bare and the encased joint (MPa), for 30 GPa concrete.", w=[3126, 1180, 1180, 1180, 1180, 1180],
    head=["Case", "Straight part, hoop", "Peak hoop", "Peak ÷ straight", "Peak von Mises", "Peak hoop, % of bare"],
    rows=[r3("Bare joint, full thrust", B), ["Encased, frictionless, full thrust"]] + [r3(f"Gap {g:.2f} mm" if g else "No gap", G(g)) for g in (0, .05, .1, .15, .2, .25, .3)] +
         [["Encased, frictionless, no thrust"]] + [r3(f"Gap {g:.2f} mm" if g else "No gap", R["thrust"]["%g" % g]) for g in (0, .1, .2)] + [["Encased, fully bonded, full thrust"], r3("No gap", BD)],
    note="The straight part is read 0.62 to 0.88 m from the joint and the peak within 0.70 m of it.")
add("fig", file=FD+"Figure_3.png", name="Figure 3", w=602, h=278, alt="Hoop stress along the inside and outside of the bend for the bare joint and three gaps",
    cap="**Figure 3.** Mid-wall hoop stress along the pipe, bare and in 30 GPa concrete, at (a) the inside and (b) the outside of the bend. Plotted by an AI-written script.")
add("fig", file=FD+"Figure_4.png", name="Figure 4", w=602, h=255, alt="Maps of contact pressure on the unrolled interface for no gap, 0.2 mm and 0.25 mm",
    cap="**Figure 4.** Contact pressure on the unrolled interface near the joint, for 30 GPa concrete. Grey areas have no contact. The colour scale stops at 2.5 MPa; higher values occur only at the joint line. At 0.25 mm the faint patch is the light touch that balances the push at the joint. Plotted by an AI-written script.")
H2("Effect of the gap")
P(f"""A gap gives the stress back (Figure 5). Up to about 0.22 mm the peak rises in a straight line, by {f1(slope)} MPa for each 0.01 mm of gap. Over this range the joint adds no more than {f0(max(r_all))}% to the straight part. At *g*_{{c}} = {f3(gc)} mm the
straight pipe loses the concrete. Between *g*_{{c}} and *g*_{{j}} = {f3(gj)} mm the joint bears on it only in a crescent at the inside of the bend (Figure 4), and the peak climbs from {f0(G(.23)["max"])} MPa at 0.23 mm to {f0(G(.25)["max"])} MPa at 0.25 mm. Beyond *g*_{{j}} the
encased joint is a bare joint.""")
add("fig", file=FD+"Figure_5.png", name="Figure 5", w=602, h=347, alt="Peak hoop stress against the initial gap for three concrete moduli",
    cap="**Figure 5.** Peak hoop stress in the steel against the initial gap, for three values of the concrete modulus. Equation (9) is drawn up to 0.9*g*_{c}. Plotted by an AI-written script.")
short = max(abs(Q["short"][g]["max"] - Z["medium"][g]["max"]) for g in ("0", "0.1", "0.2"))
off = max(abs(R["off"]["%g|%s" % (g, s)]["max"] - G(g)["max"]) for g in (.1, .2) for s in ("inside", "outside"))
P(f"""The critical gap does not depend on the concrete. The three moduli in Figure 5 give very different stresses when the gap is small, but the curves meet at *g*_{{c}}. The reason is plain from equation (6): until the gap is closed the pipe has not touched
the concrete, so the stiffness of the concrete plays no part. The position of the pipe matters little as well. If it rests against one side of its hole, at the inside or the outside of the bend, the peak changes by less than {f0(np.ceil(off))} MPa for the same
total clearance. Shortening the block to 1.0 m on each side of the joint, with legs of 1.5 m, changes the peak by {f1(short)} MPa at most.""")
H2("Test of the formulas")
pmod = lambda E, g: 100*(published(shell(Ec=E*1e3), g)/R["modulus"]["%g|%g" % (E, g)]["max"] - 1)
P(f"""Figure 6 compares the formulas with the contact model for concrete moduli from 1 to 40 GPa. Where the support is soft, the published formula agrees with the model within 2%: the difference is {sgn(pub[2.5,0])}% at 2.5 GPa with no gap. This is close to the rock moduli
of 3 and 8 GPa that Lechner et al. studied, and it checks the contact model against independent work on an encased mitre. As the concrete stiffens, the formula falls below the model. In 30 GPa concrete it is {f0(-pub[30,0])}% low with no gap,
{f0(-pub[30,.1])}% low at 0.1 mm and {f0(-pub[30,.2])}% low at 0.2 mm.""")
SP = SE[30]; dstr = straight(SP, 0) - SP["p"]*SP["Ks"]/(SP["Ks"] + SP["k"])*SP["r"]/SP["t"]
P(f"""Two simplifications cancel for soft support but not for stiff concrete. Leaving the thrust out of the pressure sharing lowers the stress, by {f0(dstr)} MPa at 30 GPa. Replacing the solid by springs raises it, because springs yield under the narrow ring load
where a solid does not. The local rise is {f1(rise(SP, False))} MPa on springs and {f1(rise(SP))} MPa from equation (8). Equation (9) contains both effects. Over the angles, walls, moduli and block sizes of Table 4 it stays between {f1(-min(errs))}% below and {f1(max(errs))}%
above the model. The largest excess is for a 15° joint with no gap, on the safe side. Above 0.9*g*_{{c}} contact is being lost around the joint and equation (9) no longer applies.""")
add("fig", file=FD+"Figure_6.png", name="Figure 6", w=602, h=278, alt="Three formulas and the contact model against the modulus of the concrete",
    cap="**Figure 6.** Peak hoop stress from the contact model and from three formulas against the modulus of the concrete, (a) with no gap and (b) with a gap of 0.1 mm. The shaded band marks the rock moduli studied by Lechner et al. Plotted by an AI-written script.")
add("table", cap="**Table 4.** Peak hoop stress in the encased steel from the contact model, and the difference of the formulas from it. Each row changes one value of the reference joint.",
    w=[1766, 800, 900, 900, 900, 830, 830, 830, 1270], head=["Case", "*g*_{c} (mm)", "Model, no gap (MPa)", "Model, 0.5*g*_{c} (MPa)", "Model, 0.9*g*_{c} (MPa)", "Eq. (9), no gap (%)", "Eq. (9), 0.5*g*_{c} (%)", "Eq. (9), 0.9*g*_{c} (%)", "Published, no gap (%)"],
    rows=rows4, note=f"Positive differences are on the safe side. The rows for angle, wall and block radius were computed on the second mesh ({sum(Z['medium']['dofs'].values()):,} degrees of freedom). For the reference joint it differs from the reference mesh by less than 0.05 MPa at gaps up to 0.2 mm.")

H1("Discussion")
H2("The critical gap is a strain")
P(f"""Equation (6) turns the critical gap into a simple rule: the concrete stops helping when the gap divided by the radius exceeds the hoop strain of the bare pipe. For this joint that is {f2(1e3*gc/S["r"])}‰. The gaps expected in practice lie on both sides of it. At
0.25‰, the value typical of cooling,{{{{HS09}}}} the peak is about {f0(at(g25))} MPa, or {f0(100*at(g25)/B["max"])}% of the bare value. At 0.3‰, the lower end of the design range,{{{{LECHC}}}} it is {f0(at(g30))} MPa, or {f0(100*at(g30)/B["max"])}%. At the upper end, 1.0‰, the concrete gives no help
at all. An unrestrained pipe shrinks by {f2(1e3*gc/S["r"])}‰ when it cools by {f0(dT)} °C, for an expansion coefficient of 12 × 10^{{−6}} per °C.""")
P("""The rule also shows which penstocks are most exposed. The free strain is proportional to *pr*_{m}/(*Et*), so a lightly stressed pipe such as this one loses its concrete at a smaller gap than a highly stressed one.""")
H2("What the concrete must withstand")
cc, ct = G(0)["concrete"]["hoop_straight"], T0["concrete"]["hoop_straight"]
P(f"""The full reduction needs uncracked concrete. With no gap, the model gives a hoop tension of {f1(cc)} MPa at the bore of the block, and {f1(ct)} MPa when there is no thrust. The mean tensile strength of C25/30 concrete is 2.6 MPa.{{{{EC2}}}} Cracking is therefore
likely at small gaps. Once cracks run through a free-standing block, only its reinforcement can restrain the pipe. Hoop bars of 20 mm at 200 mm spacing on a 600 mm radius, for example, have a stiffness of about {f0(bars)} N/mm³ against {f1(S["Ks"])} N/mm³ for the steel
ring, and by equation (5) the peak returns to about {f0(100*after/B["max"])}% of the bare value. Su et al. likewise concluded that reinforcement is needed to keep an anchor block whole.{{{{SU}}}}""")
H2("Meaning for design")
P("""A joint whose gap cannot be verified should be designed as a bare one. Equation (2) gives the stress. No gap, modulus or interface condition studied here gave a higher peak than the bare joint. This agrees with the practice of
designing encased penstocks for the full internal pressure.{{USBR}} Where contact is secured, for example by grouting, and the block is reinforced, equation (9) gives the peak stress in the steel. A mitre of this angle then needs no
extra allowance. The published spring formula should not be used in concrete without the correction for thrust.""")
H2("Limits")
P("""The analysis is linear elastic and the concrete does not crack in the model. Weld shape, residual stress, temperature change in service and external water pressure are left out. So is the bending of the wall where the pipe leaves
the block, which needs its own check. The block and the gap are assumed, and the angle has yet to be confirmed from a fabrication drawing. The ANSYS model covers the bare joint only. The encased results rest on one program, on
equations (3) to (5), and on the agreement with the published formula at low stiffness. They should be repeated in a second program and compared with strain measurements on an encased joint.""")

H1("Conclusions")
add("n", items=[
 f"The 4.5° mitre raises the hoop stress of the bare pipe by {f0(100*(B['max']/S['ref']-1))}%, to {f1(B['max'])} MPa. Classical theory, a solid model and an ANSYS shell model agree on this peak within 1%.",
 f"Concrete in contact removes nearly all of this rise. In uncracked 30 GPa concrete with no gap the peak is {f1(pk0)} MPa, and the joint adds only {f0(100*(G(0)['max']/G(0)['straight']-1))}% to the straight pipe.",
 f"The benefit ends when the gap reaches the free hoop strain of the pipe times its radius, which is {f2(gc)} mm here. This limit does not depend on the concrete. The full bare-pipe stress is back at {f2(gj)} mm.",
 f"The published formula for embedded mitres fits soft support but is {f0(-pub[30,0])}% low in 30 GPa concrete with no gap. Equation (9) adds the contraction caused by the thrust and the local stiffness of a solid. It stays between {f0(-min(errs))}% below and {f0(max(errs))}% above the model over the range studied.",
 "Unless the gap is controlled and the block is reinforced, the joint should be designed as a bare pipe."])

H1("Author contributions")
P("[[To be confirmed by both authors.]] Ashish Gautam: conceptualisation, methodology, investigation (solid-model runs), project administration, writing – review and editing. Sandesh Acharya: investigation (ANSYS models), validation, writing – review and editing.")
H1("Statements and declarations")
for h, x in (("Ethical considerations", "Not applicable."), ("Consent to participate", "Not applicable."), ("Consent for publication", "Not applicable."),
             ("Declaration of conflicting interest", "[[To be confirmed by both authors.]] The authors declared no potential conflicts of interest with respect to the research, authorship and/or publication of this article."),
             ("Funding statement", "[[To be confirmed by both authors.]] The authors received no financial support for the research, authorship and/or publication of this article."),
             ("Data availability", "The model script, the figure script and the result files are supplied as supplementary material. The ANSYS files are available from the corresponding author on request. [[To be confirmed.]] The name of the project is withheld.")):
    add("h3", h); P(x)
H1("References")
add("refs", items=[])
H1("Appendix 1. Notation")
add("nota", items=[["*a*, *b*, *c*", "bore radius of the pipe, outer radius of the pipe, outer radius of the block"], ["*D*", "bending stiffness of the wall"], ["*E*, *E*_{c}", "elastic modulus of steel, of concrete"], ["*g*_{0}, *g*_{c}, *g*_{j}", "initial gap, critical gap, gap at which the joint is also free"],
    ["*k*, *K*_{s}", "radial stiffness of the block, of the steel ring, per unit area of the middle surface"], ["*N*_{x}", "axial force in the pipe per unit length of circumference"], ["*p*, *p*_{e}", "internal pressure, pressure left to expand the pipe"], ["*q*, *q*_{0}", "ring load at the joint, its amplitude"],
    ["*r*_{m}, *t*", "middle-surface radius, wall thickness"], ["*w*", "radial movement of the wall"], ["*β*", "inverse bending length of the wall"], ["*ε*_{θ}", "hoop strain of the bare straight pipe"], ["*θ*", "deflection angle of the joint"], ["*ν*, *ν*_{c}", "Poisson’s ratio of steel, of concrete"],
    ["*ξ*", "wave number along the pipe"], ["*σ*_{j}, *σ*_{θ}, *σ*_{max}", "hoop stress at the bare joint, in the straight encased pipe, at the encased joint"], ["Δ*σ*_{c}", "local rise in hoop stress at the encased joint"], ["*φ*", "angle around the pipe from the inside of the bend"]])

# ---------------------------------------------------------------- number the citations and write
s = json.dumps(blocks, ensure_ascii=False)
s = re.sub(r"\{\{([A-Z0-9, ]+)\}\}", cite, s)
blocks = json.loads(s)
unused = [k for k in REF if k not in order]
if unused: raise SystemExit(f"uncited: {unused}")
next(b for b in blocks if b["t"] == "refs")["items"] = [REF[k] for k in order]
json.dump({"meta": dict(title=TITLE, author="Ashish Gautam and Sandesh Acharya", description="Manuscript for The Journal of Strain Analysis for Engineering Design", keywords="mitred bend; penstock; concrete encasement; interface gap"), "blocks": blocks}, open("content.json", "w"), ensure_ascii=False, indent=1)
plain = lambda x: re.sub(r"\*|_\{|\^\{|\}|\[\[|\]\]", "", x)
wc = lambda x: len(plain(x).split())
i0 = next(i for i, b in enumerate(blocks) if b.get("x") == "Introduction"); i1 = next(i for i, b in enumerate(blocks) if b.get("x") == "Author contributions"); ab = next(i for i, b in enumerate(blocks) if b.get("x") == "Abstract")
body = sum(wc(b.get("x", "")) + sum(wc(t) for t in b.get("items", [])) for b in blocks[i0:i1]); caps = sum(wc(b.get("cap", "")) for b in blocks); tabs = sum(wc(" ".join(str(c) for r in [b["head"]] + b["rows"] for c in r)) for b in blocks if b["t"] == "table")
print("abstract", wc(blocks[ab + 1]["x"]), "| body", body, "| captions", caps, "| tables", tabs, "| body+captions", body + caps, "| refs", len(order)); print("formula range", NUM); print("order", order)
print("bars", round(bars, 3), "after", round(after, 1), "surface", round(surf_h, 1), round(surf_a, 1), "mesh change", round(mx, 3), "off-centre", round(off, 2))
