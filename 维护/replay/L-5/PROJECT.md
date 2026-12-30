# Advancing a flow

Inferred aim: predict how a velocity field changes while keeping a physical update. For two shear layers, both bands bend. Removing learning keeps the equations but uses centred differences and the unadjusted rate (K2:243–251, K1:85–139).

K9:10–11 starts BaseTrainer. Configuration selects Method (K6:133–134), with constraints active, internal input normalization off, normal returns and no cutoff (K6:149–153). YOLO and DeepONetCNN are separate options (K5:40–45, K7:45–49,110–117). No resolved configuration or run identity survives.

Trace the K1:85–139 path. LoadJHTDB supplies past and current velocity, spacing, intervals and parameters (K10:107–119,138–141, units unspecified). After scaling, learned corrections around centred derivatives enter fixed 2D Navier–Stokes, including numerical pressure gradients (K2:182–202, K1:24–45, K4:208–212). History and the sign of rate change modulate a learned rate correction (K2:114–120,266–280). Add interval times corrected rate, rescale and return next velocity and current pressure (K2:310–311, K1:85–139,161–175). Training compares next velocity to its label by Smooth L1 (K6:250–251,361–372). Continuous validation reuses the corrected rate and replaces the latest velocity in refreshed data (K8:516–529,565–571).

K8:206–215 names vorticity diagnostics. J column 2 resembles K(b) at matching times. K(b) supports a vorticity interpretation but has another scale. Neither conversion nor producer is established. This could be a reference simulation alone.

## Independent decision

How do learned corrections change the velocity step as two straight shear layers bend? After inspecting A–K, choose J double shear layer, column 2 rows 1 and 2, t = 0 [250,117,464,331] and t = 4 [250,370,464,584], shared key [269,853,445,870] from −6.5 through 0 to +6.5. Register these flow views with the start and later state of repeated velocity updates, never as measured inputs, outputs or one interval. Both signed bands remain distinct across their width. K(b) t = 4 to 6 starts bent and concentrates change near two cores. J t = 8 obscures continuity. The speed pairs in C/F/H change less clearly or lose correspondence. Merger, decay, diagnostic errors and scores cannot show this correspondence as directly.
