"""Shallow mitred joint of a steel penstock: bare, and inside a concrete block with a gap at the interface.

Reproduces every number, table and chart in:
  A. Gautam and S. Acharya, "Hoop stress at a shallow mitred penstock joint: bare pipe, concrete encasement
  and the interface gap" (manuscript, December 2026).

What the model does
  * Linear-elastic 3D solids, 27-node hexahedra. One leg is modelled: the joint plane and the bend plane are symmetry planes.
  * The steel leg carries internal pressure and, at its far end, the closed-end thrust p*pi*a^2 (or a fraction of it).
  * The concrete is a thick mitred cylinder around the pipe. Steel and concrete are meshed with matching nodes.
  * Contact is frictionless and one-sided: the concrete can push on the pipe but cannot pull it. An initial gap is allowed.
    The flexibility of each body is condensed to the interface, and the contact forces follow from an active-set iteration
    that ends when no node is in tension and no gap is negative. A fully bonded case is solved separately.
  * Stresses are extrapolated from the Gauss points to the nodes, averaged between elements, and read in the leg's own axes.
  * The bore pressure is scaled by r_m/a so that the hoop force equals that of a shell loaded on its middle surface.

Run     python Mitre_Joint_Contact_Model.py all        (about 30 minutes; needs 8 GB of memory)
        python Mitre_Joint_Contact_Model.py quick      (a two-minute check on a coarse mesh)
Output  results_main.json, results_param.json, results_mesh.json; Figure_1.png ... Figure_6.png with Mitre_Joint_Figures.py
Needs   Python 3, numpy, scipy, matplotlib, scikit-fem (tested with 12.0.2)
Units   metres, MPa and MN inside the solid model; millimetres, MPa and N in the shell theory.

Written and run by Claude Opus 5.6 (Anthropic) on 25 December 2026 for A. Gautam and S. Acharya.
"""
import json
import sys
import time
import numpy as np
from scipy.integrate import quad
from scipy.linalg import cho_factor, cho_solve
from scipy.sparse import bmat, coo_matrix, csc_matrix, identity
from scipy.sparse.linalg import splu

ES, NUS, NUC = 2.0e5, 0.30, 0.20            # steel modulus (MPa), Poisson's ratios of steel and concrete
P, A, T, THETA = 2.60, 0.500, 0.012, 4.5    # pressure (MPa), bore radius (m), wall (m), deflection angle (degrees)
C, LB, L = 1.5, 1.5, 2.0                    # block radius, block half-length, leg length (m)

# ------------------------------------------------------------------------------------------------ shell theory (mm, MPa, N)


def shell(theta=THETA, t=12., a=500., p=P, Ec=3e4, c=1500., thrust=1.):
    r, b = a + t/2, a + t
    Nx = thrust*p*a*a/(2*r)                                              # axial force per unit length
    Ks, D = ES*t/r**2, ES*t**3/12/(1 - NUS**2)
    k = Ec/(r*((c*c + b*b)/(c*c - b*b) + NUC)) if Ec else 0.            # thick cylinder, free ends
    return dict(r=r, b=b, t=t, p=p, Nx=Nx, Ks=Ks, D=D, beta=(Ks/(4*D))**.25, k=k, q=2*Nx*np.sin(np.radians(theta)/2),
                pe=p - NUS*Nx/r, Epc=Ec/(1 - NUC**2) if Ec else 0., theta=theta, ref=p*r/t)


def bare(S):
    """Hoop stress at the joint of the bare pipe: inside and outside of the bend (equation (2))."""
    d = ES/S["r"]*S["q"]*S["beta"]/(2*S["Ks"])
    return S["ref"] + d, S["ref"] - d


def straight(S, g):
    """Hoop stress away from the joint with a gap g (equations (4) and (5))."""
    w = S["pe"]/S["Ks"]
    if S["k"] and g < w:
        w = (S["pe"] + S["k"]*g)/(S["Ks"] + S["k"])
    return ES*w/S["r"] + NUS*S["Nx"]/S["t"]


def rise(S, solid=True):
    """Local hoop rise at the inside of the joint while in contact: elastic solid (equation (8)) or plain springs."""
    f = lambda x: 1/(S["D"]*x**4 + S["Ks"] + S["k"] + (S["Epc"]*x/2 if solid else 0.))
    return ES/S["r"]*S["q"]/np.pi*quad(f, 0, 15/np.sqrt(S["r"]*S["t"]), limit=500)[0]


def gaps(S):
    """Critical gap (straight part just free) and the gap at which the joint is also free (equations (6) and (7))."""
    w = S["pe"]/S["Ks"]
    return w, w + S["q"]*S["beta"]/(2*S["Ks"])


def published(S, g, Lm=1500.):
    """Lechner, Greiner and Krueger (2013), equations (1)-(4), (16) and (19), with the block stiffness k as bedding."""
    cS, cF, r, t, n = S["Ks"], S["k"], S["r"], S["t"], S["Nx"]
    tn = np.tan(np.radians(S["theta"])/2)
    pS = g*cS + (S["p"] - g*cS)*cS/(cS + cF)
    pA = ((pS*r - 2*n) + n*cF/(cS + cF))*tn/Lm
    return (pS + pA)*r/t + n/t*1.285*np.sqrt(r/t)*(cS/(cS + cF))**.75*tn


# ------------------------------------------------------------------------------------------------ solid model (m, MPa, MN)
from skfem import (Basis, BilinearForm, ElementHex2, ElementVector, FacetBasis, LinearForm, MappingIsoparametric,  # noqa: E402
                   MeshHex, MeshHex2)
from skfem.helpers import ddot, dot, eye, sym_grad, trace  # noqa: E402

# A slightly looser Newton tolerance for locating face points inside curved elements.
_inv = MappingIsoparametric.invF
MappingIsoparametric.invF = lambda self, x, tind=None, newton_max_iters=60, newton_tol=1e-10: _inv(
    self, x, tind=tind, newton_max_iters=newton_max_iters, newton_tol=newton_tol)

MESH = {"coarse": dict(nphi=8, h0=.012, g=1.60, hmax=.25, nr=3, nt=1), "medium": dict(nphi=12, h0=.006, g=1.40, hmax=.16, nr=4, nt=1),
        "fine": dict(nphi=16, h0=.004, g=1.30, hmax=.12, nr=5, nt=1), "finest": dict(nphi=20, h0=.003, g=1.26, hmax=.11, nr=5, nt=2)}


def grade(length, h0, g, hmax):
    s, h = [0.], h0
    while s[-1] < length - 1e-12:
        s.append(s[-1] + h)
        h = min(h*g, hmax)
    s = np.array(s)
    return s*length/s[-1]


class Body:
    """One material, meshed in (s, phi, rho) and mapped to a leg whose first end is cut by the joint plane x = 0."""

    def __init__(self, s, nphi, rho, alpha, Lj, E, nu):
        m = MeshHex.init_tensor(s, np.linspace(0, np.pi, nphi + 1), rho)
        on = lambda i, v: (lambda x: np.isclose(x[i], v))
        self.f = {"joint": m.facets_satisfying(on(0, 0.)), "end": m.facets_satisfying(on(0, s[-1])), "inner": m.facets_satisfying(on(2, rho[0])),
                  "sym": m.facets_satisfying(lambda x: np.isclose(x[1], 0) | np.isclose(x[1], np.pi))}
        m2 = MeshHex2.from_mesh(m)
        self.S, self.F, self.Q = (q.copy() for q in m2.doflocs)
        self.ca, self.sa = np.cos(alpha), np.sin(alpha)
        self.ta = self.sa/self.ca
        y, z = self.Q*np.cos(self.F), self.Q*np.sin(self.F)
        j = y*self.ta                                                     # the leg starts here, along its own axis
        ax = np.where(self.S <= Lj, j + (Lj - j)*self.S/Lj, self.S)
        self.mesh = MeshHex2(np.vstack([ax*self.ca - y*self.sa, ax*self.sa + y*self.ca, z]), m2.t)
        self.el = ElementVector(ElementHex2())
        self.ib = Basis(self.mesh, self.el, intorder=5)
        self.N, self.E = self.ib.N, E
        lam, mu = E*nu/((1 + nu)*(1 - 2*nu)), E/(2*(1 + nu))
        self.lam, self.mu = lam, mu
        self.K = BilinearForm(lambda u, v, w: ddot(lam*eye(trace(sym_grad(u)), 3) + 2*mu*sym_grad(u), sym_grad(v))).assemble(self.ib).tocsc()
        key = {tuple(np.round(p, 7)): i for i, p in enumerate(self.mesh.doflocs.T)}
        node = np.array([key[tuple(np.round(p, 7))] for p in self.ib.doflocs.T])
        self.dof = np.sort(np.argsort(node, kind="stable").reshape(-1, 3), axis=1).T          # dof[component, node]
        assert (node[self.dof] == np.arange(self.dof.shape[1])).all()
        g = np.array([.5 - np.sqrt(.15), .5, .5 + np.sqrt(.15)])
        lag = lambda t, i: np.prod([(t - g[j])/(g[i] - g[j]) for j in range(3) if j != i], axis=0)
        self.lat = np.array(np.meshgrid([0, .5, 1], [0, .5, 1], [0, .5, 1], indexing="ij")).reshape(3, -1)
        idx = np.array([[int(np.argmin(abs(g - v))) for v in row] for row in self.ib.quadrature[0]])
        self.W = np.array([[np.prod([lag(self.lat[k, a], idx[k, b]) for k in range(3)]) for b in range(27)] for a in range(27)])
        self.XL = np.asarray(self.ib.mapping.F(self.lat))
        self.e, self.n = np.array([self.ca, self.sa, 0.]), np.array([-self.sa, self.ca, 0.])   # leg axis; towards the inside of the bend

    def nodal(self, u, rho, scale=1.):
        """Hoop, axial, radial and von Mises stress at the nodes on radius rho, in the axes of the leg."""
        G = self.ib.interpolate(u).grad
        eps = .5*(G + np.swapaxes(G, 0, 1))
        S = np.einsum("ab,ijeb->ijea", self.W, self.lam*np.einsum("ii...->...", eps)*np.eye(3)[:, :, None, None] + 2*self.mu*eps)*scale
        x = self.XL
        ax, y, z = np.tensordot(self.e, x, (0, 0)), np.tensordot(self.n, x, (0, 0)), x[2]
        r = np.hypot(y, z)
        k = abs(r - rho) < 2e-6
        cf, sf, up = (y/r)[k], (z/r)[k], np.array([0, 0, 1.])
        er, eh = self.n[:, None]*cf + up[:, None]*sf, -self.n[:, None]*sf + up[:, None]*cf
        ee, Q = np.repeat(self.e[:, None], k.sum(), 1), S[:, :, k]
        comp = lambda a: np.einsum("iq,ijq,jq->q", a, Q, a)
        vm = np.sqrt(1.5*(np.einsum("ijq,ijq->q", Q, Q) - np.einsum("iiq->q", Q)**2/3))
        phi, dist = np.degrees(np.arctan2(sf, cf)), ax[k] - y[k]*self.ta
        _, first, inv = np.unique(np.c_[np.round(dist, 6), np.round(phi, 3)], axis=0, return_index=True, return_inverse=True)
        inv, cnt = inv.ravel(), np.bincount(inv.ravel())
        mean = lambda v: np.bincount(inv, v)/cnt
        return dict(phi=phi[first], dist=dist[first], hoop=mean(comp(eh)), axial=mean(comp(ee)), radial=mean(comp(er)), vm=mean(vm))


class Joint:
    def __init__(self, theta=THETA, t=T, c=C, Lb=LB, L=L, mesh="fine", Ec=3e4, block=True):
        o = self.o = MESH[mesh]
        al = np.radians(theta)/2
        self.t, self.a, self.b, self.rm, self.c, self.Lb, self.al = t, A, A + t, A + t/2, c, Lb, al
        q = grade(Lb, o["h0"], o["g"], o["hmax"])
        tail = Lb + grade(L - Lb, 4*o["h0"], o["g"], o["hmax"])[1:]
        st = self.steel = Body(np.r_[q, tail], o["nphi"], np.linspace(self.a, self.b, o["nt"] + 1), al, Lb, ES, NUS)
        # Sideways guide at the far end of the leg: rotate the in-plane freedoms of one crown node, then fix the lateral one.
        g = np.where(np.isclose(st.S, L) & np.isclose(st.F, np.pi/2) & np.isclose(st.Q, self.b))[0][:1]
        ix, iy = st.dof[0, g], st.dof[1, g]
        R = identity(st.N, format="lil")
        R[ix, ix], R[ix, iy], R[iy, ix], R[iy, iy] = st.ca, -st.sa, st.sa, st.ca
        self.R = R.tocsc()
        fixed = np.unique(np.r_[st.ib.get_dofs(st.f["joint"]).all("u^1"), st.ib.get_dofs(st.f["sym"]).all("u^3"), iy])
        self.Is = np.setdiff1d(np.arange(st.N), fixed)
        self.Kr = (self.R.T @ st.K @ self.R).tocsc()
        self.lus = splu(self.Kr[self.Is][:, self.Is])
        ax = P*A**2/(self.b**2 - A**2)                                   # closed-end thrust p*pi*a^2 as a uniform end stress
        self.F = {"p": LinearForm(lambda v, w: -P*self.rm/A*dot(w.n, v)).assemble(FacetBasis(st.mesh, st.el, facets=st.f["inner"], intorder=5)),
                  "N": LinearForm(lambda v, w: ax*dot(w.n, v)).assemble(FacetBasis(st.mesh, st.el, facets=st.f["end"], intorder=5))}
        self.u0 = {k: self.solve_steel(f) for k, f in self.F.items()}
        self.ref, self.dofs = P*self.rm/t, {"steel": int(st.N)}
        if block:
            self.add_block(c, Ec)

    def add_block(self, c, Ec):
        o, st = self.o, self.steel
        cb = self.conc = Body(grade(self.Lb, o["h0"], o["g"], o["hmax"]), o["nphi"], self.b + (c - self.b)*np.linspace(0, 1, o["nr"] + 1)**1.8, self.al, self.Lb, Ec, NUC)
        self.Ec0, self.dofs["concrete"] = Ec, int(cb.N)
        order = lambda B, i: i[np.lexsort((np.round(B.F[i], 7), np.round(B.S[i], 7)))]
        i1 = order(st, np.where(np.isclose(st.Q, self.b) & (st.S <= self.Lb + 1e-9))[0])
        i2 = order(cb, np.where(np.isclose(cb.Q, self.b))[0])
        assert len(i1) == len(i2) and np.allclose(st.mesh.doflocs[:, i1], cb.mesh.doflocs[:, i2], atol=1e-9)
        self.i1, self.i2, self.m = i1, i2, len(i1)
        hold = np.where(np.isclose(cb.F, np.pi/2) & np.isclose(cb.Q, c) & np.isclose(cb.S, 0))[0]            # block held sideways at one outer point
        fixed = np.unique(np.r_[cb.ib.get_dofs(cb.f["joint"]).all("u^1"), cb.ib.get_dofs(cb.f["sym"]).all("u^3"), cb.dof[1, hold]])
        self.Ic = np.setdiff1d(np.arange(cb.N), fixed)
        self.luc = splu(cb.K[self.Ic][:, self.Ic])
        n = st.n[:, None]*np.cos(st.F[i1])
        n[2] = np.sin(st.F[i1])
        n[0, np.isclose(st.S[i1], 0)] = 0                                # on the joint plane only in-plane movement is free
        col = np.tile(np.arange(self.m), 3)
        self.Bs = csc_matrix((n.ravel(), (st.dof[:, i1].ravel(), col)), shape=(st.N, self.m))
        self.Bc = csc_matrix((n.ravel(), (cb.dof[:, i2].ravel(), col)), shape=(cb.N, self.m))
        self.Cs = self.flexibility(self.lus, self.Is, (self.R.T @ self.Bs).tocsc())
        self.Cc = self.flexibility(self.luc, self.Ic, self.Bc)
        self.d0 = {k: self.Bs.T @ u for k, u in self.u0.items()}
        one = LinearForm(lambda v, w: dot(-w.n, v)).assemble(FacetBasis(cb.mesh, cb.el, facets=cb.f["inner"], intorder=5))
        self.area = abs(self.Bc.T @ one)

    def solve_steel(self, f):
        x = np.zeros(self.steel.N)
        x[self.Is] = self.lus.solve((self.R.T @ f)[self.Is])
        return self.R @ x

    @staticmethod
    def flexibility(lu, I, B):
        R = B[I].tocsc()
        m = R.shape[1]
        out = np.zeros((m, m))
        for a in range(0, m, 48):
            out[:, a:a + 48] = R.T @ lu.solve(R[:, a:a + 48].toarray())
        return .5*(out + out.T)

    def free(self, fN=1.):
        return self.u0["p"] + fN*self.u0["N"]

    def contact(self, gap, Ec=None, fN=1.):
        """gap in metres (one value, or one per interface node). Returns steel and concrete displacements and nodal forces."""
        Ec = Ec or self.Ec0
        Cf = self.Cs + self.Cc*(self.Ec0/Ec)
        d = self.d0["p"] + fN*self.d0["N"] - gap
        act, f = d > 0, np.zeros(self.m)
        for _ in range(300):
            f[:] = 0
            if act.any():
                f[act] = cho_solve(cho_factor(Cf[np.ix_(act, act)]), d[act])
            r = d - Cf @ f                                                # remaining overlap: must be <= 0 where f = 0
            new = np.where(act, f > 0, r > 1e-11)
            if (new == act).all():
                break
            act = new
        else:
            raise RuntimeError("contact iterations did not settle")
        uc = np.zeros(self.conc.N)
        uc[self.Ic] = self.luc.solve((self.Bc @ f)[self.Ic])*(self.Ec0/Ec)
        return self.free(fN) - self.solve_steel(self.Bs @ f), uc, f

    def bonded(self, Ec=None, fN=1.):
        """Steel and concrete tied together at the interface (stiff ties)."""
        Ec = Ec or self.Ec0
        st, cb, nS, nC = self.steel, self.conc, len(self.Is), len(self.Ic)
        ps, pc = np.full(st.N, -1), np.full(cb.N, -1)
        ps[self.Is], pc[self.Ic] = np.arange(nS), np.arange(nC)
        tie, r, c, v = 1e3*st.K.diagonal().max(), [], [], []
        for k in range(3):
            i, j = ps[st.dof[k, self.i1]], pc[cb.dof[k, self.i2]]
            both = (i >= 0) & (j >= 0)
            i, j = i[both], nS + j[both]
            r += [i, j, i, j]
            c += [i, j, j, i]
            v += [np.full(len(i), tie)]*2 + [np.full(len(i), -tie)]*2
        K = bmat([[self.Kr[self.Is][:, self.Is], None], [None, cb.K[self.Ic][:, self.Ic]*(Ec/self.Ec0)]]).tocsc()
        K = K + coo_matrix((np.concatenate(v), (np.concatenate(r), np.concatenate(c))), shape=(nS + nC,)*2).tocsc()
        F = np.zeros(nS + nC)
        F[:nS] = (self.R.T @ (self.F["p"] + fN*self.F["N"]))[self.Is]
        x = splu(K).solve(F)
        u, uc = np.zeros(st.N), np.zeros(cb.N)
        u[self.Is], uc[self.Ic] = x[:nS], x[nS:]
        return self.R @ u, uc

    # ---- results
    def report(self, u, reach=.70, far=.75):
        d = self.steel.nodal(u, self.rm)
        jn, k, w = d["dist"] < 1e-6, d["dist"] < reach, abs(d["dist"] - far) < .13
        at = lambda ph: jn & (abs(d["phi"] - ph) < .01)
        i, j = np.argmax(np.where(k, d["hoop"], -1e9)), np.argmin(np.where(k, d["hoop"], 1e9))
        r = dict(inside=d["hoop"][at(0)][0], outside=d["hoop"][at(180)][0], straight=d["hoop"][w].mean(), max=d["hoop"][i], max_phi=d["phi"][i],
                 max_mm=1e3*d["dist"][i], min=d["hoop"][j], min_phi=d["phi"][j], axial=d["axial"][w].mean(), vm=d["vm"][k].max())
        return {a: float(b) for a, b in r.items()}

    def surfaces(self, u):
        out = {}
        for nm, rho in (("outer", self.b), ("inner", self.a)):
            d = self.steel.nodal(u, rho)
            i = (d["dist"] < 1e-6) & (abs(d["phi"]) < .01)
            out[nm] = dict(hoop=float(d["hoop"][i][0]), axial=float(d["axial"][i][0]), hoop_max=float(d["hoop"][d["dist"] < .7].max()), axial_max=float(d["axial"][d["dist"] < .7].max()))
        return out

    def lines(self, u):
        d, out = self.steel.nodal(u, self.rm), {}
        for ph in (0, 90, 180):
            k = abs(d["phi"] - ph) < .01
            out[str(ph)] = [np.round(1e3*d["dist"][k], 3).tolist(), np.round(d["hoop"][k], 3).tolist()]
        return out

    def concrete(self, uc, Ec=None):
        d = self.conc.nodal(uc, self.b, (Ec or self.Ec0)/self.Ec0)
        i, w = np.argmax(np.where(d["dist"] < .7, d["hoop"], -9)), abs(d["dist"] - .75) < .13
        return dict(hoop_max=float(d["hoop"][i]), phi=float(d["phi"][i]), mm=float(1e3*d["dist"][i]), hoop_straight=float(d["hoop"][w].mean()), pressure=float(-d["radial"][w].mean()))


# ------------------------------------------------------------------------------------------------ studies
T0 = time.time()
say = lambda *a: print("%6.0f s " % (time.time() - T0), *a, flush=True)
save = lambda name, R: json.dump(R, open(name, "w"), indent=0)


def study_main(mesh="fine"):
    J, R = Joint(mesh=mesh), {}
    say("main model:", J.dofs, "interface nodes", J.m)
    u = J.free()
    R.update(dofs=J.dofs, nodes=J.m, bare={**J.report(u), "surf": J.surfaces(u), "lines": J.lines(u)}, gap={}, map={}, thrust={}, bonded={}, off={}, modulus={})
    for Ec in (3e4, 1e4, 2.5e3):
        for g in np.round(np.arange(0, .3001, .01), 2):
            u, uc, f = J.contact(g/1e3, Ec)
            r = R["gap"]["%g|%g" % (Ec/1e3, g)] = {**J.report(u), "concrete": J.concrete(uc, Ec)}
            if Ec == 3e4 and g in (0, .05, .1, .15, .2, .25):
                r.update(surf=J.surfaces(u), lines=J.lines(u))
            if Ec == 3e4 and g in (0, .1, .2, .23, .25, .27):
                R["map"]["%g" % g] = [np.round(1e3*J.steel.S[J.i1], 3).tolist(), np.round(np.degrees(J.steel.F[J.i1]), 3).tolist(), np.round(f/J.area, 4).tolist()]
    say("gap sweep")
    save("results_main.json", R)
    for Ec in (1e3, 2.5e3, 5e3, 1e4, 2e4, 3e4, 4e4):
        for g in (0, .1):
            R["modulus"]["%g|%g" % (Ec/1e3, g)] = J.report(J.contact(g/1e3, Ec)[0])
    for g in (0, .1, .2):
        u, uc, f = J.contact(g/1e3, fN=0.)
        R["thrust"]["%g" % g] = {**J.report(u), "concrete": J.concrete(uc)}
        for nm, s in (("inside", -1), ("outside", 1)):                    # pipe resting against the concrete on one side of the bend
            R["off"]["%g|%s" % (g, nm)] = J.report(J.contact(g/1e3*(1 + s*np.cos(J.steel.F[J.i1])))[0])
    save("results_main.json", R)
    for fN in (1, 0):
        u, uc = J.bonded(fN=fN)
        R["bonded"][str(fN)] = {**J.report(u), "concrete": J.concrete(uc)}
    save("results_main.json", R)
    say("main study done")


def study_param(mesh="medium"):
    R = {"bare": {}, "contact": {}}
    for t in (6, 12, 18):
        for th in (2, 4.5, 7.5, 10, 15, 20):
            J = Joint(theta=th, t=t/1e3, mesh="fine", block=False)
            R["bare"]["%g|%g" % (t, th)] = {**J.report(J.free()), "ref": J.ref}
    say("bare joints")
    for th, t, c in ((4.5, 12, 1.5), (.001, 12, 1.5), (2, 12, 1.5), (7.5, 12, 1.5), (10, 12, 1.5), (15, 12, 1.5), (4.5, 6, 1.5), (4.5, 18, 1.5), (4.5, 12, 1.), (4.5, 12, 2.)):
        J, S = Joint(theta=th, t=t/1e3, c=c, mesh=mesh), shell(theta=th, t=t, c=1e3*c)
        gc, tag = gaps(S)[0], "%g|%g|%g" % (th, t, c)
        R["contact"][tag] = {"bare": J.report(J.free())}
        for eta in (0, .5, .9, 1., 1.1, 1.2):
            R["contact"][tag]["%g" % eta] = J.report(J.contact(eta*gc/1e3)[0])
        say("theta %g, wall %g mm, block radius %g m" % (th, t, c))
    J = Joint(Lb=1., L=1.5, mesh=mesh)
    R["short"] = {"%g" % g: J.report(J.contact(g/1e3)[0], reach=.5, far=.6) for g in (0, .1, .2)}
    save("results_param.json", R)
    say("parameter study done")


def study_mesh():
    R = {}
    for m in MESH:
        J = Joint(mesh=m)
        R[m] = {"dofs": J.dofs, "nodes": J.m, "bare": J.report(J.free()), "surf": J.surfaces(J.free()), **{"%g" % g: J.report(J.contact(g/1e3)[0]) for g in (0, .1, .2, .25)}}
        say(m, J.dofs, J.m)
        save("results_mesh.json", R)
    say("mesh study done")


def quick():
    J, S = Joint(mesh="coarse"), shell()
    print("Bare joint: model %.1f / %.1f MPa, shell theory %.1f / %.1f MPa" % (J.report(J.free())["max"], J.report(J.free())["min"], *bare(S)))
    print("Critical gap %.3f mm, joint free at %.3f mm" % gaps(S))
    for g in (0, .1, .2, .3):
        m = J.report(J.contact(g/1e3)[0])["max"]
        print("Gap %.1f mm: model %.1f MPa, equation (9) %.1f MPa" % (g, m, straight(S, g) + rise(S) if g < gaps(S)[0] else bare(S)[0]))


if __name__ == "__main__":
    job = sys.argv[1] if len(sys.argv) > 1 else "all"
    if job == "quick":
        quick()
    if job in ("all", "main"):
        study_main()
    if job in ("all", "param"):
        study_param()
    if job in ("all", "mesh"):
        study_mesh()
    if job in ("all", "figures"):
        import Mitre_Joint_Figures as figs
        figs.draw()
