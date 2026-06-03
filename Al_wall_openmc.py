import openmc

# Create materials
al = openmc.Material(material_id=1, name="Aluminium", temperature=300)
al.add_element('Al', percent=1e0, percent_type='wo')
al.set_density(units='g/cm3', density=2.70)

air = openmc.Material()
air.add_element('N', percent=0.78)
air.add_element('O', percent=0.22)
air.set_density(units='kg/m3', density=1.29) # A 0°C
mats = openmc.Materials([al, air])
mats.export_to_xml()

# Create box with the Al material
# Surfaces
x1, x2 = openmc.XPlane(-2.5), openmc.XPlane(2.5)
y1, y2 = openmc.YPlane(-20.0), openmc.YPlane(20.0)
z1, z2 =openmc.ZPlane(-2.5), openmc.ZPlane(2.5)
# Cell
wall = openmc.Cell(cell_id=1, name='Al wall')
wall.region = +x1 & -x2 & +y1 & -y2 & +z1 & -z2
wall.fill = al

# Create scoring cell
# Surfaces
x1_sc, x2_sc = openmc.XPlane(-0.5), openmc.XPlane(0.5)
y1_sc, y2_sc = openmc.YPlane(-0.5), openmc.YPlane(0.5)
z1_sc,z2_sc = openmc.ZPlane(4.0), openmc.ZPlane(5.0)
# Cell
score = openmc.Cell(cell_id=2, name='Scoring Cell')
score.region = +x1_sc & -x2_sc & +y1_sc & -y2_sc & +z1_sc & -z2_sc
score.fill = air

# Create universe
sphere = openmc.Sphere(r=25, boundary_type='vacuum')
amb = openmc.Cell(cell_id=3, name='Universe Cell')
amb.region = -sphere & ~wall.region & ~score.region
amb.fill = air

univ = openmc.Universe(cells=[wall, score, amb])

geometry = openmc.Geometry(univ)
geometry.export_to_xml()

# Define source
space = openmc.stats.Point((0.0, 0.0, -8.0))
angle = openmc.stats.Isotropic() # Distribución isotrópica,
# angle = openmc.stats.Monodirectional([0.0, 0.0, 1.0]) # El vector entrega la dirección del haz
energy = openmc.stats.Discrete([5.0e3], [1.0]) # 500 keV, 100% de probabilidad para esta energía
source = openmc.IndependentSource(space=space, angle=angle, energy=energy, particle='neutron')

# Define run settings
settings = openmc.Settings()
settings.run_mode = 'fixed source'
settings.source = source
settings.batches = 20000
settings.particles = 10000
settings.export_to_xml()

# Tally
tally = openmc.Tally(name="Neutron flux")
filter_cell = openmc.CellFilter(score, filter_id=10)
filter_neutron = openmc.ParticleFilter('neutron', filter_id=11)
tally.filters = [filter_cell, filter_neutron]
tally.scores = ['flux']
tallies = openmc.Tallies([tally])
tallies.export_to_xml()


# Run the simulation
openmc.run()
