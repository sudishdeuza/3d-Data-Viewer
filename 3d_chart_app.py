import streamlit as st
import plotly.graph_objects as go
import numpy as np
import pandas as pd
from io import StringIO
import math

st.set_page_config(page_title="3D Chart Builder", layout="wide")
st.title("🧭 Interactive 3D Chart Builder")

st.sidebar.header("Chart Settings")

# Chart dimensions
col1, col2 = st.sidebar.columns(2)
with col1:
    width = st.slider("Chart Width", 400, 1600, 800)
with col2:
    height = st.slider("Chart Height", 300, 1200, 600)

# Axis titles
x_title = st.sidebar.text_input("X-axis title", "X")
y_title = st.sidebar.text_input("Y-axis title", "Y")
z_title = st.sidebar.text_input("Z-axis title", "Z")

# Chart type - Updated to include geometric shapes
chart_type = st.sidebar.selectbox("Select Chart Type", 
    ["Scatter", "Line", "Surface", "Mesh3d", "Geometric Shapes"])

# Color settings
if chart_type not in ["Surface", "Geometric Shapes"]:
    marker_color = st.sidebar.color_picker("Marker/Line Color", "#1f77b4")
    marker_size = st.slider("Marker Size", 1, 20, 5) if chart_type == "Scatter" else None
    line_width = st.slider("Line Width", 1, 10, 3) if chart_type == "Line" else None

# Initialize session state for shape management
if 'shapes' not in st.session_state:
    st.session_state.shapes = []

# Geometric shapes settings
if chart_type == "Geometric Shapes":
    st.sidebar.subheader("Shape Management")
    
    # Shape management
    col1, col2 = st.sidebar.columns(2)
    with col1:
        if st.button("➕ Add New Shape"):
            st.session_state.shapes.append({
                'type': 'Sphere',
                'color': '#FF6B6B',
                'opacity': 0.8,
                'wireframe': True,
                'position': [0.0, 0.0, 0.0],
                'visible': True,
                'radius': 1.0,
                'size': 1.0,
                'height': 2.0,
                'resolution': 20,
                'major_radius': 1.5,
                'minor_radius': 0.5,
                'base_size': 1.0,
                'hollow': False,
                'inner_radius': 0.5
            })
    with col2:
        if st.button("🗑️ Clear All Shapes"):
            st.session_state.shapes = []
    
    # Display current shapes
    if st.session_state.shapes:
        st.sidebar.write(f"📊 {len(st.session_state.shapes)} shape(s) loaded")
        
        # Shape selector for editing
        shape_to_edit = st.sidebar.selectbox(
            "Edit Shape:",
            options=list(range(len(st.session_state.shapes))),
            format_func=lambda x: f"Shape {x+1}: {st.session_state.shapes[x]['type']}"
        )
        
        if shape_to_edit is not None:
            shape = st.session_state.shapes[shape_to_edit]
            
            st.sidebar.subheader(f"Edit {shape['type']}")
            
            # Common shape properties
            shape['type'] = st.sidebar.selectbox("Shape Type", 
                ["Sphere", "Cube", "Cylinder", "Cone", "Torus", "Pyramid"], key=f"type_{shape_to_edit}")
            
            shape['color'] = st.sidebar.color_picker("Color", shape['color'], key=f"color_{shape_to_edit}")
            shape['opacity'] = st.sidebar.slider("Opacity", 0.1, 1.0, float(shape['opacity']), key=f"opacity_{shape_to_edit}")
            shape['wireframe'] = st.sidebar.checkbox("Wireframe", shape['wireframe'], key=f"wireframe_{shape_to_edit}")
            shape['visible'] = st.sidebar.checkbox("Visible", shape['visible'], key=f"visible_{shape_to_edit}")
            
            # Position - Fixed slider types
            st.sidebar.write("Position:")
            col1, col2, col3 = st.sidebar.columns(3)
            with col1:
                shape['position'][0] = st.slider("X", -5.0, 5.0, float(shape['position'][0]), 0.1, key=f"pos_x_{shape_to_edit}")
            with col2:
                shape['position'][1] = st.slider("Y", -5.0, 5.0, float(shape['position'][1]), 0.1, key=f"pos_y_{shape_to_edit}")
            with col3:
                shape['position'][2] = st.slider("Z", -5.0, 5.0, float(shape['position'][2]), 0.1, key=f"pos_z_{shape_to_edit}")
            
            # Shape-specific parameters
            if shape['type'] == "Sphere":
                shape['radius'] = st.sidebar.slider("Radius", 0.1, 5.0, float(shape['radius']), 0.1, key=f"sphere_radius_{shape_to_edit}")
                shape['resolution'] = st.sidebar.slider("Resolution", 10, 50, int(shape['resolution']), 1, key=f"sphere_res_{shape_to_edit}")
                
            elif shape['type'] == "Cube":
                shape['size'] = st.sidebar.slider("Size", 0.1, 5.0, float(shape['size']), 0.1, key=f"cube_size_{shape_to_edit}")
                
            elif shape['type'] == "Cylinder":
                shape['radius'] = st.sidebar.slider("Radius", 0.1, 3.0, float(shape['radius']), 0.1, key=f"cyl_radius_{shape_to_edit}")
                shape['height'] = st.sidebar.slider("Height", 0.1, 5.0, float(shape['height']), 0.1, key=f"cyl_height_{shape_to_edit}")
                shape['resolution'] = st.sidebar.slider("Resolution", 10, 50, int(shape['resolution']), 1, key=f"cyl_res_{shape_to_edit}")
                shape['hollow'] = st.sidebar.checkbox("Hollow", shape['hollow'], key=f"cyl_hollow_{shape_to_edit}")
                if shape['hollow']:
                    shape['inner_radius'] = st.sidebar.slider("Inner Radius", 0.1, float(shape['radius']-0.1), float(shape['inner_radius']), 0.1, key=f"cyl_inner_{shape_to_edit}")
                
            elif shape['type'] == "Cone":
                shape['radius'] = st.sidebar.slider("Radius", 0.1, 3.0, float(shape['radius']), 0.1, key=f"cone_radius_{shape_to_edit}")
                shape['height'] = st.sidebar.slider("Height", 0.1, 5.0, float(shape['height']), 0.1, key=f"cone_height_{shape_to_edit}")
                shape['resolution'] = st.sidebar.slider("Resolution", 10, 50, int(shape['resolution']), 1, key=f"cone_res_{shape_to_edit}")
                shape['hollow'] = st.sidebar.checkbox("Hollow", shape['hollow'], key=f"cone_hollow_{shape_to_edit}")
                if shape['hollow']:
                    shape['inner_radius'] = st.sidebar.slider("Inner Radius", 0.1, float(shape['radius']-0.1), float(shape['inner_radius']), 0.1, key=f"cone_inner_{shape_to_edit}")
                
            elif shape['type'] == "Torus":
                shape['major_radius'] = st.sidebar.slider("Major Radius", 0.5, 3.0, float(shape['major_radius']), 0.1, key=f"torus_major_{shape_to_edit}")
                shape['minor_radius'] = st.sidebar.slider("Minor Radius", 0.1, 1.5, float(shape['minor_radius']), 0.1, key=f"torus_minor_{shape_to_edit}")
                shape['resolution'] = st.sidebar.slider("Resolution", 10, 50, int(shape['resolution']), 1, key=f"torus_res_{shape_to_edit}")
                
            elif shape['type'] == "Pyramid":
                shape['base_size'] = st.sidebar.slider("Base Size", 0.1, 3.0, float(shape['base_size']), 0.1, key=f"pyr_base_{shape_to_edit}")
                shape['height'] = st.sidebar.slider("Height", 0.1, 5.0, float(shape['height']), 0.1, key=f"pyr_height_{shape_to_edit}")
            
            # Delete button for this shape
            if st.sidebar.button("❌ Delete This Shape", key=f"delete_{shape_to_edit}"):
                st.session_state.shapes.pop(shape_to_edit)
                st.rerun()

# Data input section (only for non-geometric shapes)
if chart_type != "Geometric Shapes":
    st.sidebar.subheader("Data Input")
    
    data_method = st.sidebar.radio("Data Input Method", 
        ["Manual Entry", "CSV Upload", "Function Generator"])
    
    if data_method == "Manual Entry":
        st.sidebar.info("Enter comma-separated values for each axis")
        x_values = st.sidebar.text_input("X values (comma separated)", "1,2,3,4,5")
        y_values = st.sidebar.text_input("Y values (comma separated)", "2,4,6,8,10")
        z_values = st.sidebar.text_input("Z values (comma separated)", "1,8,27,64,125")
        
        try:
            x = np.array([float(i.strip()) for i in x_values.split(",") if i.strip()])
            y = np.array([float(i.strip()) for i in y_values.split(",") if i.strip()])
            z = np.array([float(i.strip()) for i in z_values.split(",") if i.strip()])
            
            if len(x) == 0 or len(y) == 0 or len(z) == 0:
                st.sidebar.error("Please enter at least one value for each axis")
                st.stop()
                
            if len(x) != len(y) or len(x) != len(z):
                st.sidebar.warning("X, Y, and Z arrays have different lengths. Using the shortest length.")
                min_len = min(len(x), len(y), len(z))
                x = x[:min_len]
                y = y[:min_len]
                z = z[:min_len]
                
        except ValueError:
            st.sidebar.error("Please enter valid numeric values separated by commas")
            st.stop()
            
    elif data_method == "CSV Upload":
        uploaded_file = st.sidebar.file_uploader("Upload CSV file", type=['csv'])
        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file)
                if len(df.columns) < 3:
                    st.sidebar.error("CSV file must have at least 3 columns for X, Y, Z data")
                    st.stop()
                    
                col_options = df.columns.tolist()
                st.sidebar.info("Select columns for each axis:")
                col1, col2, col3 = st.sidebar.columns(3)
                with col1:
                    x_col = st.selectbox("X column", col_options, index=0)
                with col2:
                    y_col = st.selectbox("Y column", col_options, index=min(1, len(col_options)-1))
                with col3:
                    z_col = st.selectbox("Z column", col_options, index=min(2, len(col_options)-1))
                    
                x = df[x_col].dropna().values
                y = df[y_col].dropna().values
                z = df[z_col].dropna().values
                
                st.sidebar.success(f"Loaded {len(x)} data points")
                
            except Exception as e:
                st.sidebar.error(f"Error reading CSV file: {e}")
                st.stop()
        else:
            st.sidebar.info("Please upload a CSV file to continue")
            st.stop()
            
    else:  # Function Generator
        func_type = st.sidebar.selectbox("Function Type", 
            ["Paraboloid", "Sinc Function", "Wave Pattern", "Spiral"])
        
        if func_type == "Paraboloid":
            u = np.linspace(-2, 2, 30)
            v = np.linspace(-2, 2, 30)
            U, V = np.meshgrid(u, v)
            X = U
            Y = V
            Z = U**2 + V**2
            x = X.flatten()
            y = Y.flatten()
            z = Z.flatten()
            
        elif func_type == "Sinc Function":
            u = np.linspace(-8, 8, 40)
            v = np.linspace(-8, 8, 40)
            U, V = np.meshgrid(u, v)
            R = np.sqrt(U**2 + V**2)
            X = U
            Y = V
            Z = np.sin(R) / (R + 1e-8)  # Avoid division by zero
            x = X.flatten()
            y = Y.flatten()
            z = Z.flatten()
            
        elif func_type == "Wave Pattern":
            u = np.linspace(-3, 3, 35)
            v = np.linspace(-3, 3, 35)
            U, V = np.meshgrid(u, v)
            X = U
            Y = V
            Z = np.sin(np.sqrt(U**2 + V**2))
            x = X.flatten()
            y = Y.flatten()
            z = Z.flatten()
            
        else:  # Spiral
            t = np.linspace(0, 4 * np.pi, 100)
            x = t * np.cos(t)
            y = t * np.sin(t)
            z = t

# Create the plot
fig = go.Figure()

try:
    if chart_type == "Scatter":
        fig.add_trace(go.Scatter3d(
            x=x, y=y, z=z,
            mode='markers',
            name='Scatter',
            marker=dict(
                size=marker_size,
                color=marker_color
            )
        ))
        
    elif chart_type == "Line":
        fig.add_trace(go.Scatter3d(
            x=x, y=y, z=z,
            mode='lines',
            name='Line',
            line=dict(
                width=line_width,
                color=marker_color
            )
        ))
        
    elif chart_type == "Surface":
        # For surface plots, we need grid data
        if data_method == "Manual Entry" and (len(x) != len(y) or len(x) != len(z)):
            st.error("For surface plots with manual entry, X, Y, and Z must have the same number of points that can form a grid")
            st.stop()
            
        if data_method in ["Manual Entry", "CSV Upload"]:
            # Try to reshape the data into a grid
            n_points = int(np.sqrt(len(x)))
            if n_points**2 != len(x):
                st.error(f"Surface plots require a square number of points. Found {len(x)} points.")
                st.stop()
            X = x.reshape(n_points, n_points)
            Y = y.reshape(n_points, n_points)
            Z = z.reshape(n_points, n_points)
        else:
            # Function generator already provides grid data
            X = x.reshape(len(np.unique(x)), len(np.unique(y)))
            Y = y.reshape(len(np.unique(x)), len(np.unique(y)))
            Z = z.reshape(len(np.unique(x)), len(np.unique(y)))
            
        fig.add_trace(go.Surface(x=X, y=Y, z=Z, name='Surface'))
        
    elif chart_type == "Mesh3d":
        fig.add_trace(go.Mesh3d(
            x=x, y=y, z=z,
            color=marker_color,
            opacity=0.7,
            name='Mesh'
        ))
        
    elif chart_type == "Geometric Shapes":
        # Generate all shapes from session state
        for i, shape in enumerate(st.session_state.shapes):
            if not shape.get('visible', True):
                continue
                
            pos = shape.get('position', [0.0, 0.0, 0.0])
            
            if shape['type'] == "Sphere":
                u = np.linspace(0, 2 * np.pi, shape.get('resolution', 20))
                v = np.linspace(0, np.pi, shape.get('resolution', 20))
                U, V = np.meshgrid(u, v)
                
                X = shape.get('radius', 1.0) * np.sin(V) * np.cos(U) + pos[0]
                Y = shape.get('radius', 1.0) * np.sin(V) * np.sin(U) + pos[1]
                Z = shape.get('radius', 1.0) * np.cos(V) + pos[2]
                
                if shape.get('wireframe', True):
                    # Create wireframe using lines
                    fig.add_trace(go.Scatter3d(
                        x=X.flatten(), y=Y.flatten(), z=Z.flatten(),
                        mode='markers',
                        marker=dict(size=2, color=shape['color']),
                        name=f'Sphere {i+1}'
                    ))
                else:
                    fig.add_trace(go.Surface(
                        x=X, y=Y, z=Z,
                        colorscale=[[0, shape['color']], [1, shape['color']]],
                        opacity=shape['opacity'],
                        showscale=False,
                        name=f'Sphere {i+1}'
                    ))
                
            elif shape['type'] == "Cube":
                size = shape.get('size', 1.0)
                vertices = np.array([
                    [-size/2, -size/2, -size/2],
                    [size/2, -size/2, -size/2],
                    [size/2, size/2, -size/2],
                    [-size/2, size/2, -size/2],
                    [-size/2, -size/2, size/2],
                    [size/2, -size/2, size/2],
                    [size/2, size/2, size/2],
                    [-size/2, size/2, size/2]
                ]) + np.array(pos)
                
                if shape.get('wireframe', True):
                    # Define edges for wireframe
                    edges = [
                        [0,1], [1,2], [2,3], [3,0],  # bottom
                        [4,5], [5,6], [6,7], [7,4],  # top
                        [0,4], [1,5], [2,6], [3,7]   # sides
                    ]
                    
                    x_lines, y_lines, z_lines = [], [], []
                    for edge in edges:
                        for vertex in edge:
                            x_lines.append(vertices[vertex][0])
                            y_lines.append(vertices[vertex][1])
                            z_lines.append(vertices[vertex][2])
                        x_lines.append(None)
                        y_lines.append(None)
                        z_lines.append(None)
                    
                    fig.add_trace(go.Scatter3d(
                        x=x_lines, y=y_lines, z=z_lines,
                        mode='lines',
                        line=dict(color=shape['color'], width=3),
                        name=f'Cube {i+1}'
                    ))
                else:
                    i_mesh = [0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3]
                    j_mesh = [1, 2, 4, 3, 5, 0, 3, 6, 1, 2, 7, 0]
                    k_mesh = [2, 4, 1, 5, 0, 3, 6, 1, 3, 7, 0, 2]
                    
                    fig.add_trace(go.Mesh3d(
                        x=vertices[:, 0],
                        y=vertices[:, 1],
                        z=vertices[:, 2],
                        i=i_mesh, j=j_mesh, k=k_mesh,
                        color=shape['color'],
                        opacity=shape['opacity'],
                        name=f'Cube {i+1}'
                    ))
                
            elif shape['type'] == "Cylinder":
                radius = shape.get('radius', 1.0)
                height = shape.get('height', 2.0)
                resolution = shape.get('resolution', 20)
                hollow = shape.get('hollow', False)
                
                if hollow:
                    inner_radius = shape.get('inner_radius', 0.5)
                    # Create hollow cylinder (tube)
                    theta = np.linspace(0, 2 * np.pi, resolution)
                    z_vals = np.linspace(-height/2, height/2, 10)
                    Theta, Z_vals = np.meshgrid(theta, z_vals)
                    
                    # Outer surface
                    X_outer = radius * np.cos(Theta) + pos[0]
                    Y_outer = radius * np.sin(Theta) + pos[1]
                    Z_outer = Z_vals + pos[2]
                    
                    fig.add_trace(go.Surface(
                        x=X_outer, y=Y_outer, z=Z_outer,
                        colorscale=[[0, shape['color']], [1, shape['color']]],
                        opacity=shape['opacity'],
                        showscale=False,
                        name=f'Hollow Cylinder {i+1}'
                    ))
                    
                    # Inner surface
                    X_inner = inner_radius * np.cos(Theta) + pos[0]
                    Y_inner = inner_radius * np.sin(Theta) + pos[1]
                    Z_inner = Z_vals + pos[2]
                    
                    fig.add_trace(go.Surface(
                        x=X_inner, y=Y_inner, z=Z_inner,
                        colorscale=[[0, shape['color']], [1, shape['color']]],
                        opacity=shape['opacity'],
                        showscale=False,
                        name=f'Hollow Cylinder Inner {i+1}'
                    ))
                    
                else:
                    # Solid cylinder
                    theta = np.linspace(0, 2 * np.pi, resolution)
                    z_vals = np.linspace(-height/2, height/2, 10)
                    Theta, Z_vals = np.meshgrid(theta, z_vals)
                    
                    X = radius * np.cos(Theta) + pos[0]
                    Y = radius * np.sin(Theta) + pos[1]
                    Z = Z_vals + pos[2]
                    
                    fig.add_trace(go.Surface(
                        x=X, y=Y, z=Z,
                        colorscale=[[0, shape['color']], [1, shape['color']]],
                        opacity=shape['opacity'],
                        showscale=False,
                        name=f'Cylinder {i+1}'
                    ))
                
            elif shape['type'] == "Cone":
                radius = shape.get('radius', 1.0)
                height = shape.get('height', 2.0)
                resolution = shape.get('resolution', 20)
                hollow = shape.get('hollow', False)
                
                if hollow:
                    inner_radius = shape.get('inner_radius', 0.5)
                    # Create hollow cone (frustum)
                    theta = np.linspace(0, 2 * np.pi, resolution)
                    r_vals = np.linspace(inner_radius, radius, 10)
                    Theta, R_vals = np.meshgrid(theta, r_vals)
                    
                    X = R_vals * np.cos(Theta) + pos[0]
                    Y = R_vals * np.sin(Theta) + pos[1]
                    Z = (1 - (R_vals - inner_radius)/(radius - inner_radius)) * height + pos[2] - height/2
                    
                    fig.add_trace(go.Surface(
                        x=X, y=Y, z=Z,
                        colorscale=[[0, shape['color']], [1, shape['color']]],
                        opacity=shape['opacity'],
                        showscale=False,
                        name=f'Hollow Cone {i+1}'
                    ))
                    
                else:
                    # Solid cone
                    theta = np.linspace(0, 2 * np.pi, resolution)
                    r = np.linspace(0, radius, 10)
                    Theta, R = np.meshgrid(theta, r)
                    
                    X = R * np.cos(Theta) + pos[0]
                    Y = R * np.sin(Theta) + pos[1]
                    Z = (1 - R/radius) * height + pos[2] - height/2
                    
                    fig.add_trace(go.Surface(
                        x=X, y=Y, z=Z,
                        colorscale=[[0, shape['color']], [1, shape['color']]],
                        opacity=shape['opacity'],
                        showscale=False,
                        name=f'Cone {i+1}'
                    ))
                
            elif shape['type'] == "Torus":
                u = np.linspace(0, 2 * np.pi, shape.get('resolution', 25))
                v = np.linspace(0, 2 * np.pi, shape.get('resolution', 25))
                U, V = np.meshgrid(u, v)
                
                X = (shape.get('major_radius', 1.5) + shape.get('minor_radius', 0.5) * np.cos(V)) * np.cos(U) + pos[0]
                Y = (shape.get('major_radius', 1.5) + shape.get('minor_radius', 0.5) * np.cos(V)) * np.sin(U) + pos[1]
                Z = shape.get('minor_radius', 0.5) * np.sin(V) + pos[2]
                
                fig.add_trace(go.Surface(
                    x=X, y=Y, z=Z,
                    colorscale=[[0, shape['color']], [1, shape['color']]],
                    opacity=shape['opacity'],
                    showscale=False,
                    name=f'Torus {i+1}'
                ))
                
            elif shape['type'] == "Pyramid":
                base_size = shape.get('base_size', 1.0)
                height = shape.get('height', 2.0)
                
                vertices = np.array([
                    [-base_size/2, -base_size/2, 0],
                    [base_size/2, -base_size/2, 0],
                    [base_size/2, base_size/2, 0],
                    [-base_size/2, base_size/2, 0],
                    [0, 0, height]
                ]) + np.array(pos)
                
                if shape.get('wireframe', True):
                    edges = [
                        [0,1], [1,2], [2,3], [3,0],  # base
                        [0,4], [1,4], [2,4], [3,4]   # sides
                    ]
                    
                    x_lines, y_lines, z_lines = [], [], []
                    for edge in edges:
                        for vertex in edge:
                            x_lines.append(vertices[vertex][0])
                            y_lines.append(vertices[vertex][1])
                            z_lines.append(vertices[vertex][2])
                        x_lines.append(None)
                        y_lines.append(None)
                        z_lines.append(None)
                    
                    fig.add_trace(go.Scatter3d(
                        x=x_lines, y=y_lines, z=z_lines,
                        mode='lines',
                        line=dict(color=shape['color'], width=3),
                        name=f'Pyramid {i+1}'
                    ))
                else:
                    i_mesh = [0, 0, 0, 0, 1, 1, 2, 3]
                    j_mesh = [1, 1, 2, 3, 2, 4, 4, 4]
                    k_mesh = [2, 4, 4, 4, 4, 3, 3, 0]
                    
                    fig.add_trace(go.Mesh3d(
                        x=vertices[:, 0],
                        y=vertices[:, 1],
                        z=vertices[:, 2],
                        i=i_mesh, j=j_mesh, k=k_mesh,
                        color=shape['color'],
                        opacity=shape['opacity'],
                        name=f'Pyramid {i+1}'
                    ))

    # Update layout
    fig.update_layout(
        scene=dict(
            xaxis_title=x_title,
            yaxis_title=y_title,
            zaxis_title=z_title,
            camera=dict(
                eye=dict(x=1.5, y=1.5, z=1.5)
            )
        ),
        width=width,
        height=height,
        title=f"3D {chart_type}" + (f" - {len(st.session_state.shapes)} shapes" if chart_type == 'Geometric Shapes' else ""),
        margin=dict(l=0, r=0, b=0, t=30)
    )

    # Display the chart
    st.plotly_chart(fig, use_container_width=True)

    # Data summary (only for non-geometric shapes)
    if chart_type != "Geometric Shapes":
        with st.expander("📊 Data Summary"):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("X Range", f"{x.min():.2f} - {x.max():.2f}")
            with col2:
                st.metric("Y Range", f"{y.min():.2f} - {y.max():.2f}")
            with col3:
                st.metric("Z Range", f"{z.min():.2f} - {z.max():.2f}")
            st.metric("Total Points", len(x))
            
            # Data table
            st.subheader("Data Table")
            df_display = pd.DataFrame({
                'X': x,
                'Y': y, 
                'Z': z
            })
            st.dataframe(df_display, use_container_width=True)

except Exception as e:
    st.error(f"Error creating chart: {e}")

st.markdown("---")
st.info("""
💡 **Tips:**
- **Geometric Shapes**: Add multiple shapes, adjust positions, and toggle visibility
- **Hollow Shapes**: Enable hollow option for cylinders and cones to create tubes and frustums
- **Data Input**: Use CSV upload for large datasets or function generator for quick surfaces
- **Interaction**: Click and drag to rotate, scroll to zoom, shift+drag to pan
- **Shape Management**: Edit individual shapes using the shape selector
""")
