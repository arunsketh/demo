import streamlit as st
import time

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Cartoon Clutch & Gear Demo",
    page_icon="🚗",
    layout="centered"
)

# --- SESSION STATE INITIALIZATION ---
if 'speed' not in st.session_state:
    st.session_state.speed = 0  # arbitrary speed units (0-100)
if 'rpm' not in st.session_state:
    st.session_state.rpm = 0    # 0-8000
if 'gear' not in st.session_state:
    st.session_state.gear = 'N'
if 'message' not in st.session_state:
    st.session_state.message = "Ready to drive! Start engine."
if 'last_gear' not in st.session_state:
    st.session_state.last_gear = 'N'

# --- CSS / ASSETS (THE CARTOON VISUALS) ---
# We use HTML/CSS to create the tires and road to keep it lightweight and "cartoonish"
def get_visuals(speed, gear):
    
    # Determine animation speed based on car speed
    # 0s is stopped, lower number is faster spin
    if speed == 0:
        anim_duration = "0s"
        road_duration = "0s"
        anim_state = "paused"
    else:
        # Calculate animation speed (inverse of car speed)
        val = max(0.1, 2.0 - (abs(speed) / 50))
        anim_duration = f"{val}s"
        road_duration = f"{val}s"
        anim_state = "running"

    # Direction logic
    direction = "normal"
    road_direction = "normal" 
    
    # If in reverse, we invert the road animation
    if gear == 'R' and speed > 0:
        # Visually, if the car goes 'backwards', the road moves 'up' (or reverse scroll)
        road_direction = "reverse" 
        direction = "reverse"

    # CSS for the Cartoon Car
    html_code = f"""
    <style>
    @keyframes spin {{
        from {{ transform: rotate(0deg); }}
        to {{ transform: rotate(360deg); }}
    }}
    
    @keyframes moveRoad {{
        from {{ background-position: 0 0; }}
        to {{ background-position: 0 100px; }}
    }}

    .container {{
        display: flex;
        flex-direction: column;
        align-items: center;
        background-color: #87CEEB; /* Sky Blue */
        border: 4px solid #333;
        border-radius: 10px;
        padding: 20px;
        overflow: hidden;
        position: relative;
    }}

    .road {{
        width: 100%;
        height: 150px;
        background: repeating-linear-gradient(
            to bottom,
            #333,
            #333 40px,
            #444 40px,
            #444 80px
        );
        /* The lane markers logic */
        background-image: linear-gradient(90deg, transparent 45%, #FFF 45%, #FFF 55%, transparent 55%);
        background-size: 100% 100px; /* Size of the lane marker loop */
        
        position: absolute;
        bottom: 0;
        left: 0;
        z-index: 1;
        
        /* Animation Control */
        animation: moveRoad {road_duration} linear infinite;
        animation-play-state: {anim_state};
        animation-direction: {road_direction};
    }}

    .car-body {{
        width: 200px;
        height: 80px;
        background-color: #FF4500; /* Cartoon Red */
        border-radius: 20px 20px 5px 5px;
        border: 3px solid #000;
        position: relative;
        z-index: 2;
        margin-top: 50px;
        display: flex;
        justify-content: space-around;
        align-items: flex-end;
        padding-bottom: -15px;
    }}

    .window {{
        width: 60px;
        height: 35px;
        background-color: #DEF;
        border: 2px solid #000;
        border-radius: 10px 10px 0 0;
        margin-bottom: 25px;
    }}

    .wheel {{
        width: 50px;
        height: 50px;
        background-color: #222;
        border-radius: 50%;
        border: 3px dashed #FFF; /* This creates the visual spinning effect */
        position: relative;
        bottom: -20px;
        
        /* Wheel Spin Animation */
        animation: spin {anim_duration} linear infinite;
        animation-play-state: {anim_state};
        animation-direction: {direction};
    }}
    
    .hubcap {{
        width: 10px;
        height: 10px;
        background-color: #BBB;
        border-radius: 50%;
        position: absolute;
        top: 17px;
        left: 17px;
    }}

    </style>

    <div class="container">
        <div class="road"></div>
        <div class="car-body">
            <div class="window"></div>
            <div class="window"></div>
        </div>
        <div style="width: 200px; display: flex; justify-content: space-between; position: relative; top: -25px; z-index: 3;">
            <div class="wheel"><div class="hubcap"></div></div>
            <div class="wheel"><div class="hubcap"></div></div>
        </div>
    </div>
    """
    return html_code

# --- LOGIC HANDLERS ---

def calculate_physics(throttle, brake, clutch_in, selected_gear):
    """
    Updates the speed and RPM based on inputs.
    """
    current_speed = st.session_state.speed
    
    # Gear Definitions (Max speed per gear, Acceleration factor)
    # Neutral has 0 drive. Reverse is negative.
    gear_ratios = {
        'N': {'max': 0, 'accel': 0},
        'R': {'max': 20, 'accel': 0.5},
        '1': {'max': 30, 'accel': 2.0},
        '2': {'max': 50, 'accel': 1.5},
        '3': {'max': 70, 'accel': 1.0},
        '4': {'max': 90, 'accel': 0.8},
        '5': {'max': 120, 'accel': 0.5},
    }

    # 1. BRAKE LOGIC (Happens regardless of gear)
    if brake > 0:
        current_speed -= (brake * 2) # Deceleration
        if current_speed < 0: current_speed = 0
        st.session_state.message = "🛑 Braking..."

    # 2. GEAR CHANGE CHECK
    # Check if user changed gear without clutch
    if selected_gear != st.session_state.last_gear:
        if not clutch_in:
            st.session_state.message = "⚙️💥 CRUNCH! You ground the gears! Hold Clutch to shift."
            # Force gear back to previous (simulating lockout)
            return st.session_state.last_gear 
        else:
            st.session_state.message = f"✅ Shifted to {selected_gear} Smoothly."
            st.session_state.last_gear = selected_gear

    # 3. THROTTLE LOGIC
    if throttle > 0:
        if selected_gear == 'N' or clutch_in:
            # Revving engine but no power to wheels
            st.session_state.rpm = throttle * 80 # Just show RPM noise
            # Speed decays due to friction if clutch is in or neutral
            current_speed *= 0.95 
            if selected_gear == 'N':
                st.session_state.message = "🔊 Engine Revving (Neutral)"
            else:
                st.session_state.message = "🔊 Engine Revving (Clutch In - Coasting)"
        else:
            # Clutch OUT, In Gear -> Drive
            ratio = gear_ratios[selected_gear]
            target_speed = ratio['max'] * (throttle / 100)
            
            # Accelerate towards target
            if current_speed < target_speed:
                current_speed += (ratio['accel'] * (throttle/20))
            
            st.session_state.rpm = (current_speed / ratio['max']) * 7000 if ratio['max'] > 0 else 0
            
            if selected_gear == 'R':
                 st.session_state.message = "🔙 Reversing"
            elif selected_gear in ['1', '2', '3']:
                 st.session_state.message = "💨 Accelerating (Low Gear Torque)"
            else:
                 st.session_state.message = "🛣️ Cruising (High Gear Speed)"
    else:
        # No throttle, friction slows car
        current_speed *= 0.98
        st.session_state.rpm = 800 # Idle

    # Rounding and Bounds
    if current_speed < 0.1: current_speed = 0
    st.session_state.speed = current_speed
    
    return selected_gear

# --- UI LAYOUT ---

st.title("Interactive Transmission Simulator")
st.caption("Learn how Clutch, Gears, and Tyres interact!")

# 1. CONTROLS (Inputs)
st.sidebar.header("Controls")

# Clutch (Toggle)
clutch_pressed = st.sidebar.toggle("🦶 Clutch Pedal", value=False)
if clutch_pressed:
    st.sidebar.success("Clutch is ENGAGED (Disconnected)")
else:
    st.sidebar.warning("Clutch is RELEASED (Connected)")

# Gear Selector
gear_options = ['R', 'N', '1', '2', '3', '4', '5']
# We use a radio because it's easier to see all options like a shifter H-pattern
selected_gear_input = st.sidebar.select_slider("🕹️ Gear Stick", options=gear_options, value=st.session_state.gear)

st.sidebar.markdown("---")
# Pedals
throttle_val = st.sidebar.slider("🔥 Throttle (Gas)", 0, 100, 0)
brake_val = st.sidebar.slider("🛑 Brake", 0, 50, 0)


# --- PROCESSING LOOP ---
# Update physics based on the inputs above
actual_gear = calculate_physics(throttle_val, brake_val, clutch_pressed, selected_gear_input)
# Sync state
st.session_state.gear = actual_gear


# --- DISPLAY SECTION ---

# 1. The Cartoon View (HTML/CSS)
st.markdown(get_visuals(st.session_state.speed, st.session_state.gear), unsafe_allow_html=True)

# 2. Dashboard
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Gear", st.session_state.gear)
with col2:
    st.metric("Speed", f"{int(st.session_state.speed)} mph")
with col3:
    st.metric("RPM", f"{int(st.session_state.rpm)}")

# 3. Instruction / Feedback Box
st.info(st.session_state.message)

# 4. Instructions Expander
with st.expander("📖 How to Drive (Read Me)"):
    st.markdown("""
    **Controls:**
    * **Throttle:** Increases engine speed. If Clutch is UP and Gear is engaged, Car moves.
    * **Brake:** Slows the vehicle.
    * **Clutch:** **MUST** be 'On' (Engaged) to change gears smoothly.
    
    **Gear Guide:**
    * **N (Neutral):** Engine revs, car rolls to stop.
    * **1-3:** High power, easy to start moving.
    * **4-5:** Cruising speeds.
    * **R:** Reverse (Road moves upward).
    
    **Try this:** 1. Turn Clutch **ON**.
    2. Select **Gear 1**.
    3. Turn Clutch **OFF**.
    4. Increase **Throttle**.
    """)
