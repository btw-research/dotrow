/** All distances are in one shared coordinate system, typically pixels. */
export type Coordinates = ArrayLike<number> | Iterable<number>;
export type Placement = {
  dx: Float64Array;
  dy: Float64Array;
  movement: number;
  violation: number;
  /** Minimum tolerance accepted by the coordinate scale check. */
  resolution: number;
};
export function rails(
  anchors: Coordinates,
  options?: { diameter?: number; tolerance?: number },
): Placement & { status: "placed" | "unresolved"; height: number; gap: number; horizontal: number };
