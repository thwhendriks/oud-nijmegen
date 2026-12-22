"""B1.7.7 Wachtrijhekken: de ijzeren hekken tussen de rijen voor de loketten."""
from ..interieur_bogen import draai


def bouw(B, h):
    # F65730 en ZN36252 tonen doorlopende wachtrijhekken tot voorbij de beugels.
    st, z, uit = h.st, h.z, h.uit
    lengte = h.g["hek_m"]+h.g["beugel_m"]
    for x in h.grenzen[1:-1]:
        for j in range(4):
            q = st.p(x, z, uit+.03+lengte*j/3)
            draai(B, q.x, q.y, z, [(hoog, w, mat) for hoog, w, mat in [
                  (0, .051, "brons"), (.064, .05, "brons"), (.117, .022, "ijzer"),
                  (.81, .019, "beslag"), (.85, .031, "brons"), (.884, .022, "ijzer"),
                  (1.01, .022, "beslag"), (1.05, .038, "beslag"), (1.088, 0, "beslag")]], 10)
        for hh in (.128, .84, 1.018):
            B.staaf("brons", st.p(x, z+hh, uit), st.p(x, z+hh, uit+.03+lengte), .022, 10)
