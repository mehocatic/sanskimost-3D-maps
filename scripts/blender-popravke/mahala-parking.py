"""Parking u Mahali od džamije do Plaze, prema satelitskom snimku (nov 2026).
Auta se parkiraju paralelno uz istočnu ivicu (strana pijace), u nastavku postojeće
parking trake uz Plazu (počinje kod y -458). Oznake su iste kao u Hamzibegovoj uz pijacu:
poprečna crta na granici mjesta i T-glava 2 m od ivice.
"""
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
