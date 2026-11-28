"""Parking along the loop mosque -> Mahala -> Plaza -> Hamzibegova, after Street View (Nov 2026).
- remove the recessed side bays on the loop (they do not exist)
- Hamzibegova north of the Plaza: parallel bays painted on the asphalt along the old market (west) side
- south facade of the Plaza: asphalt lot with a narrow white gravel strip along the wall
"""
import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
