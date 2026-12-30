The inferred aim is to forecast earthquake ground motion across a grid. A wavefront can move beyond its last known position. Copying that frame would leave it stationary. The dense model learns to advance a spatial memory and read a field from it (K3:8–54).

K1:25–36,68–86,101–116 defaults to LEM_dense → AEConvLEM_dense. Sparse sampling (K7:97–136), plain LEM with re-encoding (K2:45–57), other recurrent cells and transformers are alternatives. No launch or checkpoint identity is given.

From all_input.npy, fixed slicing takes 30 three-channel frames every other sample on a 344 × 224 crop (K8:9–11,30–47). Three learned stride-two layers produce 144 maps of 43 × 28 (K6:5–9,27–34). Two stacked ConvLEM cells pass both state pairs to corresponding forecast cells. Each updates z before y through learned gates (K5:69–83). Random input starts prediction. Upper y then both drives the next step and decodes to each returned three-channel frame (K3:8–71, K6:63–67,96–102).

Training fits 30 futures with Huber and Adam. Validation feeds predicted blocks back for 6 × 30 + 15 frames before scoring against targets (K1:122–125,155–166,179–214). C(a) shows signed snapshots in m/s on X,Y in km. No plotter ties these to a run, component or conversion. K9:49–77 reduces two components to peak speed and first peak index. Those maps could agree despite erroneous waveforms.

## Independent figure decision

How does a forecast advance while returning a full field at every step? Follow the lower arcs of C(a), ground truth 21.75 s [55,49,160,208] to 30.45 s [161,49,266,208], shared −0.28 to +0.28 m/s key [51,376,294,404]. Register these at the earlier and later sides as reference motion only, with the corresponding 30.45 s prediction [161,211,266,370] beside its reference as an illustration of the returned quantity. No call timing or model attribution. The front spreads and bends right while the central opening remains identifiable. At 39.15 s separate arcs disappear. The aligned 21.75 s pair alone makes propagation invisible. B, D and E resolve stations, not the evolving grid. A, F and remaining B and C panels collapse time or show errors.
