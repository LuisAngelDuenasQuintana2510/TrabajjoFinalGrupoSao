import sys
import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.patches import FancyArrowPatch

states = {"q0", "q1", "q2", "q3", "q4", "q5", "q6"}
alphabet = {"a", "e", "r"}

# Transiciones basadas exactamente en tu imagen
delta = {
    ("q0", "a"): "q1",  # Carrito -> Validar
   
    ("q1", "a"): "q2",  # Validar -> Preparación
    ("q1", "e"): "q1",  # [Bucle] Error al validar
    ("q1", "r"): "q0",  # [Retroceso] Reintentar desde cero
   
    ("q2", "a"): "q3",  # Preparación -> Tránsito
    ("q2", "e"): "q2",  # [Bucle] Error en preparación
   
    ("q3", "a"): "q4",  # Tránsito -> Centro Dist.
   
    ("q4", "a"): "q5",  # Centro Dist. -> Reparto
   
    ("q5", "a"): "q6",  # Reparto -> Entregado (FIN)
    ("q5", "r"): "q4"   # [Retroceso] Nadie en casa -> Centro Dist.
}

q0 = "q0"       # Estado Inicial
F = {"q6"}      # Estado Final (Aceptación)

# ==========================================
# 2. MOTOR DE SIMULACIÓN
# ==========================================
def run(s):
    q, steps = q0, [q0]
    for i, ch in enumerate(s):
        if (q, ch) not in delta:
            raise ValueError(f"CRASH: No hay camino desde {q} con la letra '{ch}'")
        q = delta[(q, ch)]
        steps.append(q)
    return steps, q in F

# ==========================================
# 3. CONFIGURACIÓN GRÁFICA (Visualización)
# ==========================================
G = nx.MultiDiGraph()
G.add_nodes_from(states)
for (src, char), dst in delta.items():
    G.add_edge(src, dst, key=char, label=char)

# Posición LINEAL (Igual a tu dibujo en papel)
pos = {
    "q0": (0, 0), "q1": (1, 0), "q2": (2, 0), "q3": (3, 0),
    "q4": (4, 0), "q5": (5, 0), "q6": (6, 0)
}

# Etiquetas para mostrar en el gráfico (Nombre real debajo del Q)
labels_map = {
    "q0": "q0\n(Carrito)", "q1": "q1\n(Validar)", "q2": "q2\n(Prep)",
    "q3": "q3\n(Viaje)", "q4": "q4\n(Centro)", "q5": "q5\n(Reparto)",
    "q6": "q6\n(FIN)"
}

def _mid(p1, p2, o=0.10):
    (x1, y1), (x2, y2) = p1, p2
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    nx_, ny_ = -dy, dx
    L = (nx_**2 + ny_**2)**0.5 or 1
    return mx + o * nx_ / L, my + o * ny_ / L

def draw_step(current, idx, sym=None):
    plt.clf()
   
    # 1. Dibujar Nodos
    node_colors = ['#4CAF50' if n == current else '#87CEEB' for n in G.nodes()] # Verde actual, Azul resto
    node_sizes = [2500 if n == current else 1500 for n in G.nodes()]
    widths = [3 if n in F else 1 for n in G.nodes()]
   
    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=node_sizes,
                           linewidths=widths, edgecolors="black")
   
    # Etiquetas de texto dentro de los nodos
    nx.draw_networkx_labels(G, pos, labels=labels_map, font_size=8)

    # 2. Dibujar Aristas (Flechas)
    for u, v, k, d in G.edges(keys=True, data=True):
        lbl = d['label']
       
        # Estilo por defecto (recto)
        connection = "arc3,rad=0"
       
        # Caso A: Bucle sobre sí mismo (ej. q1->e->q1)
        if u == v:
            x, y = pos[u]
            plt.gca().add_patch(FancyArrowPatch((x, y+0.1), (x+0.1, y+0.1),
                                connectionstyle="arc3,rad=4", arrowstyle='-|>',
                                mutation_scale=15, color='gray'))
            plt.text(x, y+0.35, lbl, ha='center', color='red', fontweight='bold')
            continue
           
        # Caso B: Retroceso (ej. q5->r->q4) - Curva por abajo
        if u > v:
            connection = "arc3,rad=-0.5"
           
        nx.draw_networkx_edges(G, pos, edgelist=[(u, v)], connectionstyle=connection,
                               arrowstyle='-|>', arrowsize=15, edge_color='black')
       
        # Etiqueta de la flecha
        offset = -0.2 if u > v else 0.1
        lx, ly = _mid(pos[u], pos[v], offset)
        plt.text(lx, ly, lbl, fontsize=10, ha='center',
                 bbox=dict(boxstyle="circle", fc="white", ec="gray", alpha=0.8))

    # Título y Estado
    status = "¡ACEPTADA!" if (current in F) else "PROCESANDO..."
    input_char = f"Entrada: '{sym}'" if sym else "INICIO"
    plt.title(f"Paso {idx} | {input_char} | Estado: {current} | {status}", fontsize=12)
    plt.axis('off')
    plt.pause(1.0) # Velocidad de la animación

# ==========================================
# 4. EJECUCIÓN PRINCIPAL
# ==========================================
if __name__ == '__main__':
    # Si ejecutas sin argumentos, te pide la cadena
    print("--- SIMULADOR DE PEDIDOS ONLINE (7 Estados) ---")
    print("Alfabeto: 'a' (avanzar), 'e' (error), 'r' (reintentar/retroceder)")
   
    cadena = sys.argv[1] if len(sys.argv) > 1 else input("Ingresa la cadena (ej. aaaaaa): ").strip()
   
    try:
        steps, accepted = run(cadena)
        print(f"\nProcesando: {cadena}")
        print(f"Ruta: {steps}")
        print(f"Resultado Final: {'ACEPTADA' if accepted else 'RECHAZADA'}")
       
        # Iniciar Animación
        plt.ion()
        draw_step(steps[0], 0)
        for i, char in enumerate(cadena):
            draw_step(steps[i+1], i+1, char)
        plt.ioff()
        plt.show()

    except Exception as e:
        print(f"\nERROR: La cadena fue rechazada inmediatamente.\nDetalle: {e}")