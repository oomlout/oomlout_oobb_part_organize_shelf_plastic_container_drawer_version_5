height = 77;
length = 175;
width = 120;
base_inset = 17.32;
corner_radius = 16;
lid_depth = 4.5;
panel_inset = 22;
shoulder = 5;
wall = 0.65;

// Fiesta tub with removable lid. Millimetres, centred in XY, base at Z=0.
// The listed size is the envelope. The mould sections are photo estimates.
component = "body"; // assembled, body, lid
lid_lift = 0;
$fn = 40;
rim_z = height - lid_depth;

module layer(inset, z, thickness, radius = corner_radius) {
    translate([0, 0, z]) linear_extrude(thickness)
        offset(r=radius) square([length-2*(inset+radius), width-2*(inset+radius)], center=true);
}

module tub() {
    difference() {
        union() {
            hull() {
                layer(base_inset+1.2, 0, .12, corner_radius-4);
                layer(base_inset, 1.3, .12, corner_radius-3);
                layer(shoulder, rim_z, 1.3);
            }
            // Narrow flange and the bead underneath the lid skirt.
            layer(1.25, rim_z+.2, 1.1);
            layer(3, rim_z+1, 1.1);
        }
        hull() {
            layer(base_inset+wall+1, wall, .12, corner_radius-4-wall);
            layer(base_inset+wall, 1.6, .12, corner_radius-3-wall);
            layer(shoulder+wall, rim_z, .12, corner_radius-wall);
            layer(shoulder+wall, height, .1, corner_radius-wall);
        }
    }
}

module lid() {
    difference() {
        hull() {
            layer(0, rim_z, .65);
            layer(.8, height-.6, .1);
            layer(1.45, height-.1, .1);
        }
        // Clearance around the tub bead and a shallow, stepped top panel.
        layer(1.1, rim_z-1, 3.35);
        hull() {
            layer(4, height-1.25, .1, corner_radius-3);
            layer(3, height, .3, corner_radius-2);
        }
        hull() {
            layer(panel_inset, height-1.55, .1, 8);
            layer(panel_inset-.9, height-1.2, 1.5, 9);
        }
    }
}

rotate([0,0,90]) if (component=="body" || component=="assembled") color([.87,.94,.96,.5]) tub();
rotate([0,0,90]) if (component=="lid" || component=="assembled")
    translate([0,0,lid_lift]) color([.92,.96,.98,.55]) lid();
