"""
models/entities.py
──────────────────
Entidades del dominio FashionDB aplicando Encapsulamiento, Herencia y Polimorfismo.
"""

from utils.exceptions import ValidationError


class Persona:
    """Clase base para personas dentro del dominio de moda."""

    def __init__(self, nombres: str, apellidos: str):
        self.nombres = nombres
        self.apellidos = apellidos

    @property
    def nombres(self) -> str:
        return self.__nombres

    @nombres.setter
    def nombres(self, valor: str):
        if not valor or not str(valor).strip():
            raise ValidationError("El nombre es obligatorio.")
        if len(str(valor).strip()) > 50:
            raise ValidationError("El nombre no puede superar los 50 caracteres.")
        self.__nombres = str(valor).strip()

    @property
    def apellidos(self) -> str:
        return self.__apellidos

    @apellidos.setter
    def apellidos(self, valor: str):
        if not valor or not str(valor).strip():
            raise ValidationError("Los apellidos son obligatorios.")
        if len(str(valor).strip()) > 50:
            raise ValidationError("Los apellidos no pueden superar los 50 caracteres.")
        self.__apellidos = str(valor).strip()

    def to_dict(self) -> dict:
        return {"nombres": self.nombres, "apellidos": self.apellidos}

    def __str__(self) -> str:
        return f"{self.nombres} {self.apellidos}"


class Disenador(Persona):
    """Subclase que hereda de Persona y añade atributos propios de un diseñador."""

    def __init__(
        self,
        nombres: str,
        apellidos: str,
        especialidad: str = "",
        anos_experiencia: int = 0,
        imagen: str = "",
        id_disenador: int = None,
    ):
        super().__init__(nombres, apellidos)
        self.id_disenador = id_disenador
        self.especialidad = especialidad
        self.anos_experiencia = anos_experiencia
        self.imagen = imagen

    @property
    def id_disenador(self):
        return self.__id_disenador

    @id_disenador.setter
    def id_disenador(self, valor):
        if valor is not None:
            try:
                val_int = int(valor)
                if val_int <= 0:
                    raise ValidationError("El ID del diseñador debe ser positivo.")
                self.__id_disenador = val_int
            except (ValueError, TypeError):
                raise ValidationError("El ID del diseñador debe ser numérico.")
        else:
            self.__id_disenador = None

    @property
    def especialidad(self) -> str:
        return self.__especialidad

    @especialidad.setter
    def especialidad(self, valor: str):
        texto = str(valor).strip() if valor else ""
        if len(texto) > 50:
            raise ValidationError("La especialidad no puede superar los 50 caracteres.")
        self.__especialidad = texto

    @property
    def anos_experiencia(self) -> int:
        return self.__anos_experiencia

    @anos_experiencia.setter
    def anos_experiencia(self, valor):
        if isinstance(valor, bool):
            raise ValidationError("Los años de experiencia deben ser un número entero.")
        try:
            anos = int(valor)
        except (ValueError, TypeError):
            raise ValidationError("Los años de experiencia deben ser un número entero.")
        if anos < 0:
            raise ValidationError("Los años de experiencia no pueden ser negativos.")
        self.__anos_experiencia = anos

    @property
    def imagen(self) -> str:
        return self.__imagen

    @imagen.setter
    def imagen(self, valor: str):
        texto = str(valor).strip() if valor else ""
        if len(texto) > 255:
            raise ValidationError("La ruta de la imagen no puede superar los 255 caracteres.")
        self.__imagen = texto

    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({
            "id_disenador": self.id_disenador,
            "especialidad": self.especialidad,
            "anos_experiencia": self.anos_experiencia,
            "imagen": self.imagen,
        })
        return data

    def to_tuple(self) -> tuple:
        return (self.id_disenador, self.nombres, self.apellidos, self.especialidad, self.anos_experiencia, self.imagen)

    def __str__(self) -> str:
        return f"[{self.id_disenador or 'NUEVO'}] {self.nombres} {self.apellidos} — Esp: {self.especialidad} ({self.anos_experiencia} años exp.)"


class RecursoInventario:
    """Clase base para recursos o insumos dentro del inventario de moda."""

    def __init__(self, codigo: str, nombre: str):
        self.codigo = codigo
        self.nombre = nombre

    @property
    def codigo(self) -> str:
        return self.__codigo

    @codigo.setter
    def codigo(self, valor: str):
        if not valor or not str(valor).strip():
            raise ValidationError("El código es obligatorio.")
        if len(str(valor).strip()) > 20:
            raise ValidationError("El código no puede superar los 20 caracteres.")
        self.__codigo = str(valor).strip()

    @property
    def nombre(self) -> str:
        return self.__nombre

    @nombre.setter
    def nombre(self, valor: str):
        if not valor or not str(valor).strip():
            raise ValidationError("El nombre del material es obligatorio.")
        if len(str(valor).strip()) > 50:
            raise ValidationError("El nombre no puede superar los 50 caracteres.")
        self.__nombre = str(valor).strip()

    def to_dict(self) -> dict:
        return {"codigo": self.codigo, "nombre": self.nombre}

    def __str__(self) -> str:
        return f"[{self.codigo}] {self.nombre}"


class Material(RecursoInventario):
    """Subclase que hereda de RecursoInventario y añade atributos propios de un material."""

    def __init__(
        self,
        codigo: str,
        nombre: str,
        tipo: str = "",
        precio_unitario: float = 0.0,
        stock_minimo: int = 0,
    ):
        super().__init__(codigo, nombre)
        self.tipo = tipo
        self.precio_unitario = precio_unitario
        self.stock_minimo = stock_minimo

    @property
    def tipo(self) -> str:
        return self.__tipo

    @tipo.setter
    def tipo(self, valor: str):
        texto = str(valor).strip() if valor else ""
        if len(texto) > 50:
            raise ValidationError("El tipo de material no puede superar los 50 caracteres.")
        self.__tipo = texto

    @property
    def precio_unitario(self) -> float:
        return self.__precio_unitario

    @precio_unitario.setter
    def precio_unitario(self, valor):
        if isinstance(valor, bool):
            raise ValidationError("El precio unitario debe ser un valor numérico.")
        try:
            precio = float(valor)
        except (ValueError, TypeError):
            raise ValidationError("El precio unitario debe ser un valor numérico.")
        if precio < 0:
            raise ValidationError("El precio unitario no puede ser negativo.")
        self.__precio_unitario = precio

    @property
    def stock_minimo(self) -> int:
        return self.__stock_minimo

    @stock_minimo.setter
    def stock_minimo(self, valor):
        if isinstance(valor, bool):
            raise ValidationError("El stock mínimo debe ser un número entero.")
        try:
            stock = int(valor)
        except (ValueError, TypeError):
            raise ValidationError("El stock mínimo debe ser un número entero.")
        if stock < 0:
            raise ValidationError("El stock mínimo no puede ser negativo.")
        self.__stock_minimo = stock

    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({
            "tipo": self.tipo,
            "precio_unitario": self.precio_unitario,
            "stock_minimo": self.stock_minimo,
        })
        return data

    def to_tuple(self) -> tuple:
        return (self.codigo, self.nombre, self.tipo, self.precio_unitario, self.stock_minimo)

    def __str__(self) -> str:
        return f"[{self.codigo}] {self.nombre} — Tipo: {self.tipo} (${self.precio_unitario})"
