from collections import deque
from datetime import datetime



class Nodo:
    def __init__(self, procedimiento: str, timestamp: str = None):
        self.procedimiento = procedimiento
        self.timestamp = timestamp or datetime.now().strftime("%H:%M:%S")
        self.siguiente = None  # puntero al siguiente nodo

    def to_dict(self):
        return {"procedimiento": self.procedimiento, "timestamp": self.timestamp}




class ListaSimpleIntervencion:


    def __init__(self):
        self.cabeza = None  # primer nodo
        self._tamanio = 0

    def agregar_intervencion(self, procedimiento: str):
       
        nuevo = Nodo(procedimiento)
        if self.cabeza is None:
            self.cabeza = nuevo
        else:
            actual = self.cabeza
            while actual.siguiente is not None:
                actual = actual.siguiente
            actual.siguiente = nuevo
        self._tamanio += 1

    def obtener_historial(self) -> list:
        
        historial = []
        actual = self.cabeza
        while actual is not None:
            historial.append(actual.to_dict())
            actual = actual.siguiente
        return historial

    def tamanio(self) -> int:
        return self._tamanio

    def __len__(self):
        return self._tamanio



class Paciente:
    def __init__(self, id_paciente: int, nombre: str, edad: int,
                 nivel_triage: int, motivo: str):
        self.id_paciente = id_paciente
        self.nombre = nombre
        self.edad = edad
        self.nivel_triage = nivel_triage  
        self.motivo = motivo
        self.hora_ingreso = datetime.now().strftime("%H:%M:%S")
        self.signos_vitales = {}
  
        self.historial_intervenciones = ListaSimpleIntervencion()
        self.historial_intervenciones.agregar_intervencion("Triage inicial")

    def registrar_signo_vital(self, signo: str, valor):
        self.signos_vitales[signo] = valor

    def to_dict(self):
        return {
            "id": self.id_paciente,
            "nombre": self.nombre,
            "edad": self.edad,
            "nivel_triage": self.nivel_triage,
            "motivo": self.motivo,
            "hora_ingreso": self.hora_ingreso,
            "signos_vitales": self.signos_vitales,
            "historial": self.historial_intervenciones.obtener_historial(),
        }

    def nivel_triage_texto(self):
        niveles = {
            1: "🔴 Crítico",
            2: "🟠 Urgente",
            3: "🟡 Urgente menor",
            4: "🔵 Menos urgente",
            5: "🟢 No urgente",
        }
        return niveles.get(self.nivel_triage, "Desconocido")



class ArrayCamasUCI:
    
    TOTAL_CAMAS = 15

    def __init__(self):
       
        self._camas = [None] * self.TOTAL_CAMAS

    def asignar_cama(self, paciente: Paciente) -> int:
        """Asigna la primera cama libre. Retorna índice o -1 si no hay."""
        for i in range(self.TOTAL_CAMAS):
            if self._camas[i] is None:
                self._camas[i] = paciente
                return i
        return -1  

    def liberar_cama(self, indice: int) -> Paciente:
        """Libera una cama por índice y retorna el paciente."""
        if 0 <= indice < self.TOTAL_CAMAS and self._camas[indice] is not None:
            paciente = self._camas[indice]
            self._camas[indice] = None
            return paciente
        return None

    def estado_cama(self, indice: int) -> dict:
        """Acceso O(1) por índice para ver estado de cama."""
        if 0 <= indice < self.TOTAL_CAMAS:
            paciente = self._camas[indice]
            return {
                "indice": indice,
                "numero": indice + 1,
                "ocupada": paciente is not None,
                "paciente": paciente.to_dict() if paciente else None,
            }
        return None

    def estado_todas(self) -> list:
        """Retorna el estado de todas las camas."""
        return [self.estado_cama(i) for i in range(self.TOTAL_CAMAS)]

    def camas_disponibles(self) -> int:
        return sum(1 for c in self._camas if c is None)

    def camas_ocupadas(self) -> int:
        return self.TOTAL_CAMAS - self.camas_disponibles()



class ColaEspera:
    

    def __init__(self):
        self._cola = deque()  

    def encolar(self, paciente: Paciente) -> bool:
        """Agrega paciente al final de la cola."""
        if paciente.nivel_triage in [4, 5]:
            self._cola.append(paciente)
            return True
        return False 

    def desencolar(self) -> Paciente:
       
        if self._cola:
            return self._cola.popleft()
        return None

    def ver_primero(self) -> Paciente:
       
        return self._cola[0] if self._cola else None

    def tamanio(self) -> int:
        return len(self._cola)

    def esta_vacia(self) -> bool:
        return len(self._cola) == 0

    def listar(self) -> list:
        return [p.to_dict() for p in self._cola]

    def posicion_paciente(self, id_paciente: int) -> int:
      
        for i, p in enumerate(self._cola):
            if p.id_paciente == id_paciente:
                return i + 1
        return -1



class PilaDeshacer:
   

    def __init__(self):
        self._pila = []  
    def registrar_accion(self, tipo_accion: str, descripcion: str,
                         datos_anteriores: dict = None):
        """Empuja una acción a la pila."""
        accion = {
            "tipo": tipo_accion,
            "descripcion": descripcion,
            "datos_anteriores": datos_anteriores,
            "timestamp": datetime.now().strftime("%H:%M:%S"),
        }
        self._pila.append(accion)

    def deshacer(self) -> dict:
       
        if self._pila:
            return self._pila.pop()
        return None

    def ver_ultima(self) -> dict:
      
        return self._pila[-1] if self._pila else None

    def tamanio(self) -> int:
        return len(self._pila)

    def esta_vacia(self) -> bool:
        return len(self._pila) == 0

    def historial(self) -> list:
      
        return list(reversed(self._pila))



class DirectorioMedico:
   
    def __init__(self):
        self._personal: list = [] 
        self._agregar_medico_inicial("Dr. Carlos Rodríguez", "Médico Urgencias", "UCI")
        self._agregar_medico_inicial("Dra. Ana Martínez", "Médico General", "Consulta")
        self._agregar_medico_inicial("Enf. Luis Gómez", "Enfermero Jefe", "UCI")
        self._agregar_medico_inicial("Dra. Paula Torres", "Médico Urgencias", "Trauma")

    def _agregar_medico_inicial(self, nombre, cargo, area):
        self._personal.append({"nombre": nombre, "cargo": cargo, "area": area, "activo": True})

    def agregar(self, nombre: str, cargo: str, area: str) -> bool:
        """Agrega un nuevo miembro al directorio."""
        if self.buscar(nombre):
            return False 
        self._personal.append({
            "nombre": nombre,
            "cargo": cargo,
            "area": area,
            "activo": True
        })
        return True

    def eliminar(self, nombre: str) -> bool:
       
        for i, p in enumerate(self._personal):
            if p["nombre"].lower() == nombre.lower():
                self._personal.pop(i)
                return True
        return False

    def buscar(self, nombre: str) -> dict:
        
        for p in self._personal:
            if nombre.lower() in p["nombre"].lower():
                return p
        return None

    def listar(self) -> list:
        return list(self._personal)

    def total(self) -> int:
        return len(self._personal)

    def buscar_por_area(self, area: str) -> list:
        return [p for p in self._personal if p["area"].lower() == area.lower()]



class SistemaTriageHospital:
    

    def __init__(self):
        self.camas_uci = ArrayCamasUCI()        
        self.cola_espera = ColaEspera()           
        self.pila_deshacer = PilaDeshacer()       
        self.directorio_medico = DirectorioMedico()  
        self._pacientes_registro: dict = {}       
        self._contador_id = 1

    def registrar_paciente(self, nombre: str, edad: int,
                           nivel_triage: int, motivo: str) -> Paciente:
        
        paciente = Paciente(self._contador_id, nombre, edad, nivel_triage, motivo)
        self._contador_id += 1
        self._pacientes_registro[paciente.id_paciente] = paciente

  
        self.pila_deshacer.registrar_accion(
            "REGISTRO_PACIENTE",
            f"Paciente {nombre} registrado con triage nivel {nivel_triage}",
            {"id": paciente.id_paciente}
        )

     
        if nivel_triage in [1, 2, 3]:  
            indice = self.camas_uci.asignar_cama(paciente)
            if indice >= 0:
                paciente.historial_intervenciones.agregar_intervencion(
                    f"Asignado a cama UCI #{indice + 1}"
                )
        else: 
            self.cola_espera.encolar(paciente)
            paciente.historial_intervenciones.agregar_intervencion(
                
            )

        return paciente

    def registrar_signo_vital(self, id_paciente: int,
                              signo: str, valor) -> bool:
        
        paciente = self._pacientes_registro.get(id_paciente)
        if not paciente:
            return False

        valor_anterior = paciente.signos_vitales.get(signo)
        paciente.registrar_signo_vital(signo, valor)

        paciente.historial_intervenciones.agregar_intervencion(
            f"Signo vital: {signo} = {valor}"
        )

        self.pila_deshacer.registrar_accion(
            "SIGNO_VITAL",
            f"Registrado {signo}={valor} para {paciente.nombre}",
            {"id_paciente": id_paciente, "signo": signo, "valor_anterior": valor_anterior}
        )
        return True

    def agregar_intervencion(self, id_paciente: int,
                             procedimiento: str) -> bool:
       
        paciente = self._pacientes_registro.get(id_paciente)
        if not paciente:
            return False
        paciente.historial_intervenciones.agregar_intervencion(procedimiento)
        self.pila_deshacer.registrar_accion(
            "INTERVENCION",
            f"Intervención '{procedimiento}' registrada para {paciente.nombre}",
            {"id_paciente": id_paciente, "procedimiento": procedimiento}
        )
        return True

    def dar_alta_paciente(self, id_paciente: int) -> bool:
        
        paciente = self._pacientes_registro.get(id_paciente)
        if not paciente:
            return False


        for i, cama in enumerate(self.camas_uci._camas):
            if cama and cama.id_paciente == id_paciente:
                self.camas_uci.liberar_cama(i)
                paciente.historial_intervenciones.agregar_intervencion(
                    f"Alta médica - liberada cama #{i + 1}"
                )
                self.pila_deshacer.registrar_accion(
                    "DAR_ALTA",
                    f"Alta de {paciente.nombre} desde cama #{i + 1}",
                    {"id_paciente": id_paciente, "cama_indice": i,
                     "paciente_datos": paciente.to_dict()}
                )
                return True
        return False

    def deshacer_ultima_accion(self) -> dict:
        
        accion = self.pila_deshacer.deshacer()
        if not accion:
            return {"exito": False, "mensaje": "No hay acciones para deshacer"}

        tipo = accion["tipo"]
        datos = accion.get("datos_anteriores", {})

        if tipo == "REGISTRO_PACIENTE":
            id_p = datos.get("id")
            paciente = self._pacientes_registro.pop(id_p, None)
            if paciente:
            
                for i, c in enumerate(self.camas_uci._camas):
                    if c and c.id_paciente == id_p:
                        self.camas_uci.liberar_cama(i)
            
                self.cola_espera._cola = deque(
                    p for p in self.cola_espera._cola if p.id_paciente != id_p
                )
            return {"exito": True, "accion": accion,
                    "mensaje": f"✅ Registro de paciente deshecho: {accion['descripcion']}"}

        elif tipo == "SIGNO_VITAL":
            id_p = datos.get("id_paciente")
            signo = datos.get("signo")
            val_ant = datos.get("valor_anterior")
            paciente = self._pacientes_registro.get(id_p)
            if paciente:
                if val_ant is None:
                    paciente.signos_vitales.pop(signo, None)
                else:
                    paciente.signos_vitales[signo] = val_ant
            return {"exito": True, "accion": accion,
                    "mensaje": f"✅ Signo vital revertido: {accion['descripcion']}"}

        elif tipo == "DAR_ALTA":
            id_p = datos.get("id_paciente")
            cama_i = datos.get("cama_indice")
            paciente = self._pacientes_registro.get(id_p)
            if paciente and cama_i is not None:
                if self.camas_uci._camas[cama_i] is None:
                    self.camas_uci._camas[cama_i] = paciente
            return {"exito": True, "accion": accion,
                    "mensaje": f"✅ Alta revertida: {accion['descripcion']}"}

        elif tipo == "INTERVENCION":
            
            return {"exito": True, "accion": accion,
                    "mensaje": f"✅ Intervención marcada como revertida: {accion['descripcion']}"}

        return {"exito": True, "accion": accion,
                "mensaje": f"✅ Acción deshecha: {accion['descripcion']}"}

    def atender_siguiente_en_cola(self) -> Paciente:
        
        paciente = self.cola_espera.desencolar()
        if paciente:
            paciente.historial_intervenciones.agregar_intervencion(
                "Llamado desde sala de espera para consulta"
            )
        return paciente

    def obtener_resumen(self) -> dict:
       
        return {
            "camas_uci": {
                "total": ArrayCamasUCI.TOTAL_CAMAS,
                "ocupadas": self.camas_uci.camas_ocupadas(),
                "disponibles": self.camas_uci.camas_disponibles(),
            },
            "cola_espera": {
                "pacientes_en_espera": self.cola_espera.tamanio(),
            },
            "pila_deshacer": {
                "acciones_pendientes": self.pila_deshacer.tamanio(),
            },
            "personal_medico": {
                "total_turno": self.directorio_medico.total(),
            },
            "total_pacientes_registrados": len(self._pacientes_registro),
        }

    def obtener_paciente(self, id_paciente: int) -> Paciente:
        return self._pacientes_registro.get(id_paciente)

    def listar_pacientes(self) -> list:
        return [p.to_dict() for p in self._pacientes_registro.values()]