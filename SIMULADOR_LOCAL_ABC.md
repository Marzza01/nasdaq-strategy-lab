# Simulador local A/B/C: replay historico

Ejecutar SIMULAR_MODELOS_A_B_C.cmd desde el directorio del proyecto.
El script usa exclusivamente los archivos de ticks locales NQZ6 y ESZ6
del 9 de noviembre de 2026, ventana 09:30-11:30 America/New_York.
No requiere ChatGPT ni una conexion a broker; requiere Python y las
dependencias ya instaladas del proyecto.

Cada ejecucion genera un directorio nuevo en local_replay_runs/ con
virtual_books.json y report.json. Los libros virtuales son independientes;
no se suman los resultados como si fueran una cartera. No se sobrescribe
el baseline ni se reanuda una sesion anterior.

Configuracion ilustrativa heredada: un contrato NQ equivalente por modelo,
USD 25.000 virtuales, USD 5 de comision por vuelta, 0.25 puntos de
deslizamiento por lado, limite diario USD 500 y trailing USD 1.000.
No son recomendaciones de capital ni limites garantizados; los gaps
pueden superarlos. No equivale a operar MNQ ni a una evaluacion de fondeo.

Verificacion del 2026-11-29: 244911 ticks NQ, 502200 ticks ES, 119 barras
ES cerradas entregadas al motor. A +590, B -425, C +590 USD (una
operacion cada uno). Los ledgers coinciden exactamente con risk_paper.json.
Es una sesion ya conocida, con proxies antiguos, no validacion de rentabilidad
ni paper trading en vivo. B-2026 sigue bloqueado: siete casos sin adjudicar.

El programa exige cobertura de todos los minutos, timestamps con zona
horaria, simbolos exactos, precios en tick, volumen clasificado valido y
hashes de origen estables durante la lectura. No verifica completitud
intraminuto ni autenticidad del proveedor. Usa solo la referencia cerrada
al llegar al minuto siguiente. No conecta APIs de ejecucion.

Pruebas globales: 427/427 aprobadas.
