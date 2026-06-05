import app.models.all_models as m
print("EquipoLote")
print([c.name for c in m.EquipoLote.__table__.columns])
print("HistorialEquipo")
print([c.name for c in m.HistorialEquipo.__table__.columns])
