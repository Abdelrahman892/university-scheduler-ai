import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from course import Course
from lecturer import Lecturer
from room import Room
from cultural_algorithm import CulturalAlgorithm
from genetic_algorithm import GeneticAlgorithm
from timeslot import Timeslot
from population import Population

class TimetableGUI:
    """GUI for Faculty Timetable Scheduling using Cultural Algorithm."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Faculty Timetable Scheduling - Cultural Algorithm")
        self.root.geometry("1400x900")
        
        # Modern color scheme
        self.bg_color = "#0D1B2A"      # dark navy background
        self.panel_bg = "#1A2332"      # slightly lighter panel
        self.accent_bg = "#2E5090"     # accent blue
        self.text_color = "#E8F0F8"    # light text
        self.label_color = "#7FA3C0"   # muted light blue
        self.button_color = "#00A8E8"  # bright cyan blue
        self.button_hover = "#0088BB"  # darker cyan
        self.button_fg = "#FFFFFF"     # white text
        self.success_color = "#00D94F" # green for valid
        self.error_color = "#FF4757"   # red for invalid

        # Enhanced fonts
        self.font_title = ("Segoe UI", 20, "bold")
        self.font_heading = ("Segoe UI", 14, "bold")
        self.font_label = ("Segoe UI", 10)
        self.font_button = ("Segoe UI", 10, "bold")
        self.font_listbox = ("Segoe UI", 9)
        self.font_small = ("Segoe UI", 8)

        # Apply background and defaults
        self.root.configure(bg=self.bg_color)
        
        # Data storage
        self.courses = []
        self.lecturers = []
        self.rooms = []
        self.algorithm = None  # Cultural Algorithm
        self.ga_algorithm = None  # Genetic Algorithm
        # Toggle for timetable orientation: False = times as columns, True = days as columns
        self.transpose_timetable = False
        # Keep last shown solution so we can rebuild when orientation changes
        self._last_solution = None
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the user interface."""
        # Header frame
        header_frame = tk.Frame(self.root, bg=self.accent_bg, height=70)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Title with icon-like styling
        title_label = tk.Label(
            header_frame,
            text="📅  Faculty Timetable Scheduling System",
            font=self.font_title,
            bg=self.accent_bg,
            fg=self.button_color
        )
        title_label.pack(pady=15)
        
        # Subtitle
        subtitle_label = tk.Label(
            header_frame,
            text="Powered by Cultural Algorithm",
            font=("Segoe UI", 9),
            bg=self.accent_bg,
            fg=self.label_color
        )
        subtitle_label.pack()
        
        # Main notebook with custom style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure(
            'TNotebook',
            background=self.bg_color,
            borderwidth=0
        )
        style.configure(
            'TNotebook.Tab',
            font=self.font_button,
            padding=[20, 10],
            background=self.panel_bg,
            foreground=self.label_color
        )
        style.map(
            'TNotebook.Tab',
            background=[("selected", self.accent_bg)],
            foreground=[("selected", self.button_color)]
        )
        
        self.notebook = ttk.Notebook(self.root, style='TNotebook')
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=0, pady=10)
        
        # Tab 1: Data Entry
        self.data_frame = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(self.data_frame, text="📝 Enter Data")
        self.setup_data_entry()
        
        # Tab 2: Run Algorithm
        self.run_frame = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(self.run_frame, text="⚙️  Run Algorithm")
        self.setup_run_algorithm()
        
        # Tab 3: View Results (Cultural Algorithm)
        self.results_frame = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(self.results_frame, text="📊 CA Results")
        self.setup_results_view()

        # Tab 4: Genetic Algorithm
        self.ga_frame = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(self.ga_frame, text="🧬 Run GA")
        self.setup_ga_tab()

        # Tab 5: GA Results
        self.ga_results_frame = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(self.ga_results_frame, text="📊 GA Results")
        self.setup_ga_results_view()

        # Tab 6: Performance (generation fitness plot)
        self.performance_frame = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(self.performance_frame, text="📈 Performance")
        self.setup_performance_tab()
    
    def setup_data_entry(self):
        """Setup data entry tab."""
        # Create scrollable canvas
        canvas = tk.Canvas(self.data_frame, bg=self.bg_color, highlightthickness=0)
        scrollbar = tk.Scrollbar(self.data_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.bg_color)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Lecturers section
        lecturer_frame = tk.LabelFrame(
            scrollable_frame,
            text="👨‍🏫 LECTURERS",
            font=self.font_heading,
            bg=self.panel_bg,
            fg=self.button_color,
            padx=15,
            pady=12,
            bd=2,
            relief=tk.FLAT
        )
        lecturer_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=12)
        
        # Bulk entry
        tk.Label(
            lecturer_frame,
            text="Bulk Entry (copy-paste multiple lecturers, one per line or comma-separated):",
            bg=self.panel_bg,
            fg=self.text_color,
            font=self.font_label
        ).pack(anchor=tk.W, padx=5, pady=5)

        self.lecturer_bulk_entry = tk.Text(lecturer_frame, height=6, width=60, font=self.font_label, bg=self.bg_color, fg=self.text_color, relief=tk.FLAT, bd=1)
        self.lecturer_bulk_entry.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        # Enable copy-paste with keyboard shortcuts
        self.lecturer_bulk_entry.bind('<Control-c>', lambda e: self.copy_text(self.lecturer_bulk_entry))
        self.lecturer_bulk_entry.bind('<Control-v>', lambda e: self.paste_text(self.lecturer_bulk_entry))
        self.lecturer_bulk_entry.bind('<Control-x>', lambda e: self.cut_text(self.lecturer_bulk_entry))
        # Enable right-click context menu
        self.setup_context_menu(self.lecturer_bulk_entry)
        
        bulk_btn_frame = tk.Frame(lecturer_frame, bg=self.panel_bg)
        bulk_btn_frame.pack(pady=5)
        
        tk.Button(
            bulk_btn_frame,
            text="➕ ADD MULTIPLE",
            command=self.add_lecturers_bulk,
            bg=self.button_color,
            fg=self.bg_color,
            font=self.font_button,
            relief=tk.FLAT,
            padx=12,
            pady=5,
            activebackground=self.accent_bg,
            activeforeground=self.button_color,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)
        
        # Single entry
        single_frame = tk.Frame(lecturer_frame, bg=self.panel_bg)
        single_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Label(single_frame, text="Or add single:", bg=self.panel_bg, fg=self.text_color, font=self.font_label).pack(side=tk.LEFT, padx=5)
        
        self.lecturer_entry = tk.Entry(single_frame, width=30, font=self.font_label, bg=self.bg_color, fg=self.text_color, relief=tk.FLAT, bd=1)
        self.lecturer_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            single_frame,
            text="➕ ADD",
            command=self.add_lecturer,
            bg=self.button_color,
            fg=self.bg_color,
            font=self.font_label,
            relief=tk.FLAT,
            padx=8,
            pady=3,
            activebackground=self.accent_bg,
            activeforeground=self.button_color,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=2)

        tk.Button(
            single_frame,
            text="🗑️ DELETE",
            command=self.delete_lecturer,
            bg=self.error_color,
            fg=self.bg_color,
            font=self.font_label,
            relief=tk.FLAT,
            padx=8,
            pady=3,
            activebackground=self.accent_bg,
            activeforeground=self.error_color,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=2)
        
        # Listbox
        tk.Label(lecturer_frame, text="Current Lecturers:", bg=self.panel_bg, fg=self.text_color, font=self.font_heading).pack(anchor=tk.W, padx=5, pady=(10, 5))
        
        self.lecturer_listbox = tk.Listbox(lecturer_frame, height=6, font=self.font_label, bd=1, relief=tk.FLAT, bg=self.bg_color, fg=self.text_color, selectbackground=self.accent_bg)
        self.lecturer_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Rooms section
        room_frame = tk.LabelFrame(
            scrollable_frame,
            text="🏛️ ROOMS",
            font=self.font_heading,
            bg=self.panel_bg,
            fg=self.button_color,
            padx=15,
            pady=12,
            bd=2,
            relief=tk.FLAT
        )
        room_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=12)
        
        # Bulk entry
        tk.Label(
            room_frame,
            text="Bulk Entry (copy-paste multiple rooms, one per line or comma-separated):",
            bg=self.panel_bg,
            fg=self.text_color,
            font=self.font_label
        ).pack(anchor=tk.W, padx=5, pady=5)

        self.room_bulk_entry = tk.Text(room_frame, height=6, width=60, font=self.font_label, bg=self.bg_color, fg=self.text_color, relief=tk.FLAT, bd=1)
        self.room_bulk_entry.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        # Enable copy-paste with keyboard shortcuts
        self.room_bulk_entry.bind('<Control-c>', lambda e: self.copy_text(self.room_bulk_entry))
        self.room_bulk_entry.bind('<Control-v>', lambda e: self.paste_text(self.room_bulk_entry))
        self.room_bulk_entry.bind('<Control-x>', lambda e: self.cut_text(self.room_bulk_entry))
        # Enable right-click context menu
        self.setup_context_menu(self.room_bulk_entry)
        
        bulk_room_btn_frame = tk.Frame(room_frame, bg=self.panel_bg)
        bulk_room_btn_frame.pack(pady=5)
        
        tk.Button(
            bulk_room_btn_frame,
            text="➕ ADD MULTIPLE",
            command=self.add_rooms_bulk,
            bg=self.button_color,
            fg=self.bg_color,
            font=self.font_button,
            relief=tk.FLAT,
            padx=12,
            pady=5,
            activebackground=self.accent_bg,
            activeforeground=self.button_color,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)
        
        # Single entry
        single_room_frame = tk.Frame(room_frame, bg=self.panel_bg)
        single_room_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Label(single_room_frame, text="Or add single:", bg=self.panel_bg, fg=self.text_color, font=self.font_label).pack(side=tk.LEFT, padx=5)
        
        self.room_entry = tk.Entry(single_room_frame, width=30, font=self.font_label, bg=self.bg_color, fg=self.text_color, relief=tk.FLAT, bd=1)
        self.room_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            single_room_frame,
            text="➕ ADD",
            command=self.add_room,
            bg=self.button_color,
            fg=self.bg_color,
            font=self.font_label,
            relief=tk.FLAT,
            padx=8,
            pady=3,
            activebackground=self.accent_bg,
            activeforeground=self.button_color,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=2)

        tk.Button(
            single_room_frame,
            text="🗑️ DELETE",
            command=self.delete_room,
            bg=self.error_color,
            fg=self.bg_color,
            font=self.font_label,
            relief=tk.FLAT,
            padx=8,
            pady=3,
            activebackground=self.accent_bg,
            activeforeground=self.error_color,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=2)
        
        # Listbox
        tk.Label(room_frame, text="Current Rooms:", bg=self.panel_bg, fg=self.text_color, font=self.font_heading).pack(anchor=tk.W, padx=5, pady=(10, 5))
        
        self.room_listbox = tk.Listbox(room_frame, height=6, font=self.font_label, bd=1, relief=tk.FLAT, bg=self.bg_color, fg=self.text_color, selectbackground=self.accent_bg)
        self.room_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Courses section
        course_frame = tk.LabelFrame(
            scrollable_frame,
            text="📚 COURSES",
            font=self.font_heading,
            bg=self.panel_bg,
            fg=self.button_color,
            padx=15,
            pady=12,
            bd=2,
            relief=tk.FLAT
        )
        course_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=12)
        
        # Bulk entry for courses
        bulk_course_label = tk.Label(
            course_frame,
            text="Bulk Entry (copy-paste multiple courses, one per line):",
            bg=self.panel_bg,
            fg=self.text_color,
            font=self.font_label
        )
        bulk_course_label.grid(row=0, column=0, columnspan=2, padx=5, pady=5, sticky=tk.W)
        
        format_label = tk.Label(
            course_frame,
            text="Format: CourseName|OfferedBy|ConsumedBy1,ConsumedBy2|Lecturer1:Hours1,Lecturer2:Hours2",
            bg=self.panel_bg,
            fg=self.text_color,
            font=self.font_small,
            justify=tk.LEFT
        )
        format_label.grid(row=1, column=0, columnspan=2, padx=5, pady=2, sticky=tk.W)
        
        example_label = tk.Label(
            course_frame,
            text="Example: Big Data|IS|IS,AI|Dr.Smith:4,Dr.Jones:2",
            bg=self.panel_bg,
            fg=self.text_color,
            font=self.font_small,
            justify=tk.LEFT
        )
        example_label.grid(row=2, column=0, columnspan=2, padx=5, pady=2, sticky=tk.W)
        
        self.course_bulk_entry = tk.Text(course_frame, height=6, width=80, font=self.font_label, bg=self.bg_color, fg=self.text_color, relief=tk.FLAT, bd=1)
        self.course_bulk_entry.grid(row=3, column=0, columnspan=2, padx=5, pady=5, sticky=tk.EW)
        # Enable copy-paste
        self.course_bulk_entry.bind('<Control-c>', lambda e: self.copy_text(self.course_bulk_entry))
        self.course_bulk_entry.bind('<Control-v>', lambda e: self.paste_text(self.course_bulk_entry))
        self.course_bulk_entry.bind('<Control-x>', lambda e: self.cut_text(self.course_bulk_entry))
        self.setup_context_menu(self.course_bulk_entry)
        
        bulk_course_btn_frame = tk.Frame(course_frame, bg=self.panel_bg)
        bulk_course_btn_frame.grid(row=4, column=0, columnspan=2, pady=5)
        
        tk.Button(
            bulk_course_btn_frame,
            text="➕ ADD MULTIPLE",
            command=self.add_courses_bulk,
            bg=self.button_color,
            fg=self.bg_color,
            font=self.font_button,
            relief=tk.FLAT,
            padx=12,
            pady=5,
            activebackground=self.accent_bg,
            activeforeground=self.button_color,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)
        
        # Separator
        separator = tk.Frame(course_frame, height=2, bg=self.accent_bg)
        separator.grid(row=5, column=0, columnspan=2, padx=5, pady=10, sticky=tk.EW)
        
        # Single entry section
        single_course_label = tk.Label(
            course_frame,
            text="Or add single course:",
            bg=self.panel_bg,
            fg=self.button_color,
            font=self.font_heading
        )
        single_course_label.grid(row=6, column=0, columnspan=2, padx=5, pady=(10, 5), sticky=tk.W)
        
        # Course name
        tk.Label(course_frame, text="Course Name:", bg=self.panel_bg, fg=self.text_color, font=self.font_label).grid(row=7, column=0, padx=5, pady=5, sticky=tk.W)
        self.course_name_entry = tk.Entry(course_frame, width=40, font=self.font_label, bg=self.bg_color, fg=self.text_color, relief=tk.FLAT, bd=1)
        self.course_name_entry.grid(row=7, column=1, padx=5, pady=5)
        
        # Offered by department
        tk.Label(course_frame, text="Offered By Department:", bg=self.panel_bg, fg=self.text_color, font=self.font_label).grid(row=8, column=0, padx=5, pady=5, sticky=tk.W)
        self.offered_dept_entry = tk.Entry(course_frame, width=40, font=self.font_label, bg=self.bg_color, fg=self.text_color, relief=tk.FLAT, bd=1)
        self.offered_dept_entry.grid(row=8, column=1, padx=5, pady=5)
        
        # Consumed by departments
        tk.Label(course_frame, text="Consumed By Departments (comma-separated):", bg=self.panel_bg, fg=self.text_color, font=self.font_label).grid(row=9, column=0, padx=5, pady=5, sticky=tk.W)
        self.consumed_dept_entry = tk.Entry(course_frame, width=40, font=self.font_label, bg=self.bg_color, fg=self.text_color, relief=tk.FLAT, bd=1)
        self.consumed_dept_entry.grid(row=9, column=1, padx=5, pady=5)
        
        # Requirements (lecturer: hours) - text area for copy-paste
        tk.Label(course_frame, text="Requirements (Lecturer:Hours, copy-paste multiple):", bg=self.panel_bg, fg=self.text_color, font=self.font_label).grid(row=10, column=0, padx=5, pady=5, sticky=tk.NW)
        tk.Label(course_frame, text="Format: Dr.Smith:4,Dr.Jones:2\n(one per line or comma-separated)", bg=self.panel_bg, fg=self.text_color, font=self.font_small, justify=tk.LEFT).grid(row=11, column=0, padx=5, pady=5, sticky=tk.W)
        
        self.requirements_entry = tk.Text(course_frame, height=4, width=40, font=self.font_label, bg=self.bg_color, fg=self.text_color, relief=tk.FLAT, bd=1)
        self.requirements_entry.grid(row=10, column=1, rowspan=2, padx=5, pady=5, sticky=tk.EW)
        # Enable copy-paste with keyboard shortcuts
        self.requirements_entry.bind('<Control-c>', lambda e: self.copy_text(self.requirements_entry))
        self.requirements_entry.bind('<Control-v>', lambda e: self.paste_text(self.requirements_entry))
        self.requirements_entry.bind('<Control-x>', lambda e: self.cut_text(self.requirements_entry))
        # Enable right-click context menu
        self.setup_context_menu(self.requirements_entry)
        
        # Buttons
        button_frame = tk.Frame(course_frame, bg=self.panel_bg)
        button_frame.grid(row=12, column=0, columnspan=2, pady=10)
        
        tk.Button(button_frame, text="➕ ADD COURSE", command=self.add_course, bg=self.button_color, fg=self.bg_color, font=self.font_button, relief=tk.FLAT, padx=8, pady=4, activebackground=self.accent_bg, activeforeground=self.button_color, cursor="hand2").pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="🗑️ DELETE", command=self.delete_course, bg=self.error_color, fg=self.bg_color, font=self.font_button, relief=tk.FLAT, padx=8, pady=4, activebackground=self.accent_bg, activeforeground=self.error_color, cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        # Listbox
        tk.Label(course_frame, text="Current Courses:", bg=self.panel_bg, fg=self.text_color, font=self.font_heading).grid(row=13, column=0, columnspan=2, padx=5, pady=(10, 5), sticky=tk.W)
        
        self.course_listbox = tk.Listbox(course_frame, height=8, font=self.font_label, bd=1, relief=tk.FLAT, bg=self.bg_color, fg=self.text_color, selectbackground=self.accent_bg)
        self.course_listbox.grid(row=14, column=0, columnspan=2, padx=5, pady=5, sticky=tk.EW)
        
        
        # Clear all data button
        clear_btn_frame = tk.Frame(scrollable_frame, bg=self.bg_color)
        clear_btn_frame.pack(pady=15)
        
        tk.Button(
            clear_btn_frame,
            text="🗑️ CLEAR ALL DATA",
            command=self.clear_all_data,
            bg=self.error_color,
            fg=self.bg_color,
            font=self.font_button,
            relief=tk.FLAT,
            padx=20,
            pady=8,
            activebackground=self.accent_bg,
            activeforeground=self.error_color,
            cursor="hand2"
        ).pack()
        
        # Update scroll region when window is resized
        def on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        
        scrollable_frame.bind("<Configure>", on_frame_configure)
        
        # Mouse wheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        
        canvas.bind_all("<MouseWheel>", on_mousewheel)
    
    def setup_run_algorithm(self):
        """Setup run algorithm tab."""
        # Parameters frame with modern styling
        params_frame = tk.LabelFrame(
            self.run_frame,
            text="⚙️  Algorithm Parameters",
            font=self.font_heading,
            bg=self.panel_bg,
            fg=self.button_color,
            padx=15,
            pady=15,
            relief=tk.FLAT,
            borderwidth=2
        )
        params_frame.pack(fill=tk.X, padx=20, pady=15)
        
        # Parameter grid
        param_grid = tk.Frame(params_frame, bg=self.panel_bg)
        param_grid.pack(fill=tk.X)
        
        # Population size
        tk.Label(param_grid, text="Population Size:", bg=self.panel_bg, fg=self.text_color, font=self.font_label).grid(row=0, column=0, padx=10, pady=8, sticky=tk.W)
        self.pop_size_var = tk.StringVar(value="100")
        pop_entry = tk.Entry(param_grid, textvariable=self.pop_size_var, width=15, font=self.font_label, bg=self.bg_color, fg=self.text_color, relief=tk.FLAT, bd=2)
        pop_entry.grid(row=0, column=1, padx=10, pady=8)
        
        # Max generations
        tk.Label(param_grid, text="Max Generations:", bg=self.panel_bg, fg=self.text_color, font=self.font_label).grid(row=0, column=2, padx=10, pady=8, sticky=tk.W)
        self.max_gen_var = tk.StringVar(value="1000")
        gen_entry = tk.Entry(param_grid, textvariable=self.max_gen_var, width=15, font=self.font_label, bg=self.bg_color, fg=self.text_color, relief=tk.FLAT, bd=2)
        gen_entry.grid(row=0, column=3, padx=10, pady=8)
        
        # Run button with better styling
        run_btn = tk.Button(
            self.run_frame,
            text="▶️  RUN ALGORITHM",
            command=self.run_algorithm,
            bg=self.button_color,
            fg=self.button_fg,
            font=("Segoe UI", 12, "bold"),
            relief=tk.FLAT,
            padx=30,
            pady=12,
            cursor="hand2",
            activebackground=self.button_hover,
            activeforeground=self.button_fg
        )
        run_btn.pack(pady=15)
        
        # Progress/Status with styled frame
        status_frame = tk.LabelFrame(
            self.run_frame,
            text="📊 Progress & Status",
            font=self.font_heading,
            bg=self.panel_bg,
            fg=self.button_color,
            padx=10,
            pady=10,
            relief=tk.FLAT,
            borderwidth=2
        )
        status_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(10, 20))
        
        self.status_text = scrolledtext.ScrolledText(
            status_frame,
            height=20,
            font=("Courier", 9),
            bg=self.bg_color,
            fg=self.text_color,
            relief=tk.FLAT,
            bd=2,
            wrap=tk.WORD
        )
        self.status_text.pack(fill=tk.BOTH, expand=True)
    
    def setup_results_view(self):
        """Setup results view tab."""
        # Top: Canvas-based timetable grid
        grid_header = tk.Frame(self.results_frame, bg=self.accent_bg, height=40)
        grid_header.pack(fill=tk.X, padx=0, pady=0)
        
        grid_label = tk.Label(
            grid_header,
            text="📅 TIMETABLE GRID",
            font=self.font_heading,
            bg=self.accent_bg,
            fg=self.button_color,
            padx=20
        )
        grid_label.pack(side=tk.LEFT, pady=10)

        # Orientation toggle button
        toggle_btn = tk.Button(
            grid_header,
            text="⇄ Swap Orientation",
            font=self.font_label,
            bg=self.button_color,
            fg=self.bg_color,
            relief=tk.FLAT,
            padx=10,
            cursor="hand2",
            command=lambda: self.toggle_timetable_orientation()
        )
        toggle_btn.pack(side=tk.RIGHT, padx=10, pady=6)

        self.timetable_frame = tk.Frame(self.results_frame, bg=self.panel_bg, relief=tk.FLAT, bd=1)
        self.timetable_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(10, 10))

        # Canvas for drawing grid cells
        self.timetable_canvas = tk.Canvas(
            self.timetable_frame,
            bg=self.panel_bg,
            highlightthickness=1,
            highlightbackground=self.accent_bg,
            relief=tk.FLAT
        )
        self.timetable_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Scrollbars with custom styling
        canvas_y = tk.Scrollbar(self.timetable_frame, orient=tk.VERTICAL, command=self.timetable_canvas.yview)
        canvas_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.timetable_canvas.configure(yscrollcommand=canvas_y.set)

        canvas_x = tk.Scrollbar(self.results_frame, orient=tk.HORIZONTAL, command=self.timetable_canvas.xview)
        canvas_x.pack(fill=tk.X, padx=15)
        self.timetable_canvas.configure(xscrollcommand=canvas_x.set)

        # Bind mousewheel scrolling
        self.timetable_canvas.bind("<MouseWheel>", lambda e: self.timetable_canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

        # Below: textual results
        details_header = tk.Frame(self.results_frame, bg=self.accent_bg, height=40)
        details_header.pack(fill=tk.X, padx=0, pady=0)
        
        details_label = tk.Label(
            details_header,
            text="📝 RESULTS & DETAILS",
            font=self.font_heading,
            bg=self.accent_bg,
            fg=self.button_color,
            padx=20
        )
        details_label.pack(side=tk.LEFT, pady=10)

        self.results_text = scrolledtext.ScrolledText(
            self.results_frame,
            font=("Courier", 9),
            height=12,
            bg=self.panel_bg,
            fg=self.text_color,
            relief=tk.FLAT,
            bd=1,
            state=tk.DISABLED,
            wrap=tk.WORD
        )
        self.results_text.pack(fill=tk.BOTH, expand=True, padx=15, pady=(10, 15))

    def setup_ga_results_view(self):
        """Setup GA results view tab (same design as CA results)."""
        # Top: Canvas-based timetable grid
        grid_header = tk.Frame(self.ga_results_frame, bg=self.accent_bg, height=40)
        grid_header.pack(fill=tk.X, padx=0, pady=0)
        
        grid_label = tk.Label(
            grid_header,
            text="📅 TIMETABLE GRID (GA Results)",
            font=self.font_heading,
            bg=self.accent_bg,
            fg=self.button_color,
            padx=20
        )
        grid_label.pack(side=tk.LEFT, pady=10)

        # Orientation toggle button
        toggle_btn = tk.Button(
            grid_header,
            text="⇄ Swap Orientation",
            font=self.font_label,
            bg=self.button_color,
            fg=self.bg_color,
            relief=tk.FLAT,
            padx=10,
            cursor="hand2",
            command=lambda: self.toggle_ga_timetable_orientation()
        )
        toggle_btn.pack(side=tk.RIGHT, padx=10, pady=6)

        self.ga_timetable_frame = tk.Frame(self.ga_results_frame, bg=self.panel_bg, relief=tk.FLAT, bd=1)
        self.ga_timetable_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(10, 10))

        # Canvas for drawing grid cells
        self.ga_timetable_canvas = tk.Canvas(
            self.ga_timetable_frame,
            bg=self.panel_bg,
            highlightthickness=1,
            highlightbackground=self.accent_bg,
            relief=tk.FLAT
        )
        self.ga_timetable_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Scrollbars
        canvas_y = tk.Scrollbar(self.ga_timetable_frame, orient=tk.VERTICAL, command=self.ga_timetable_canvas.yview)
        canvas_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.ga_timetable_canvas.configure(yscrollcommand=canvas_y.set)

        canvas_x = tk.Scrollbar(self.ga_results_frame, orient=tk.HORIZONTAL, command=self.ga_timetable_canvas.xview)
        canvas_x.pack(fill=tk.X, padx=15)
        self.ga_timetable_canvas.configure(xscrollcommand=canvas_x.set)

        # Bind mousewheel scrolling
        self.ga_timetable_canvas.bind("<MouseWheel>", lambda e: self.ga_timetable_canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

        # Below: textual results
        details_header = tk.Frame(self.ga_results_frame, bg=self.accent_bg, height=40)
        details_header.pack(fill=tk.X, padx=0, pady=0)
        
        details_label = tk.Label(
            details_header,
            text="📝 RESULTS & DETAILS",
            font=self.font_heading,
            bg=self.accent_bg,
            fg=self.button_color,
            padx=20
        )
        details_label.pack(side=tk.LEFT, pady=10)

        self.ga_results_text = scrolledtext.ScrolledText(
            self.ga_results_frame,
            font=("Courier", 9),
            height=12,
            bg=self.panel_bg,
            fg=self.text_color,
            relief=tk.FLAT,
            bd=1,
            state=tk.DISABLED,
            wrap=tk.WORD
        )
        self.ga_results_text.pack(fill=tk.BOTH, expand=True, padx=15, pady=(10, 15))

    def toggle_ga_timetable_orientation(self):
        """Toggle GA timetable orientation and rebuild the grid."""
        self.ga_transpose_timetable = not getattr(self, 'ga_transpose_timetable', False)
        try:
            if getattr(self, '_ga_last_solution', None) is not None:
                self.build_ga_timetable_grid(self._ga_last_solution)
            else:
                self.build_ga_timetable_grid(None)
        except Exception:
            pass

    def build_ga_timetable_grid(self, solution):
        """Build GA timetable grid (same as CA grid)."""
        # Clear previous canvas
        self.ga_timetable_canvas.delete("all")
        self.ga_timetable_canvas.configure(scrollregion=(0, 0, 0, 0))

        days = Timeslot.DAYS
        hours = Timeslot.HOURS

        # Build cell map
        cell_map = {(d_idx, h_idx): [] for d_idx in range(len(days)) for h_idx in range(len(hours))}
        course_map = {c.name: c for c in getattr(self, 'courses', [])}
        if solution:
            for course_name, lecturer_name, timeslot, room_name in solution.genes:
                key = (timeslot.day, timeslot.hour)
                hours_week = None
                course_obj = course_map.get(course_name)
                if course_obj:
                    hours_week = course_obj.requirements.get(lecturer_name)
                cell_map[key].append({
                    'course': course_name,
                    'lecturer': lecturer_name,
                    'room': room_name,
                    'hours_week': hours_week,
                    'timeslot': timeslot,
                })

        # Store cell details for click handler
        self._ga_detailed_map = {}
        for (d_idx, h_idx), items in cell_map.items():
            for it in items:
                self._ga_detailed_map.setdefault((d_idx, h_idx), []).append(
                    (it['course'], it['lecturer'], it['room'], it['timeslot'], it['hours_week'])
                )

        # Detect conflicts
        room_lecturer_conflicts = set()
        room_timeslot_map = {}
        lecturer_timeslot_map = {}

        if solution:
            for course_name, lecturer_name, timeslot, room_name in solution.genes:
                ts_key = (timeslot.day, timeslot.hour)

                room_key = (room_name, ts_key)
                if room_key in room_timeslot_map:
                    room_timeslot_map[room_key].append((course_name, lecturer_name))
                    room_lecturer_conflicts.add(ts_key)
                else:
                    room_timeslot_map[room_key] = [(course_name, lecturer_name)]

                lecturer_key = (lecturer_name, ts_key)
                if lecturer_key in lecturer_timeslot_map:
                    lecturer_timeslot_map[lecturer_key].append(course_name)
                    room_lecturer_conflicts.add(ts_key)
                else:
                    lecturer_timeslot_map[lecturer_key] = [course_name]

        # Grid dimensions
        col_width = 280
        row_height = 120
        time_col_width = 100
        header_height = 40

        # Render grid
        if not getattr(self, 'ga_transpose_timetable', False):
            # Draw header row (time slots as columns)
            x = time_col_width
            for h_idx, hour in enumerate(hours):
                cx = x + col_width // 2
                time_str = self._format_timeslot_range(Timeslot(0, h_idx))
                self.ga_timetable_canvas.create_text(cx, header_height // 2, text=time_str, font=self.font_label, fill="#FFFFFF")
                x += col_width

            # Draw day rows
            y = header_height
            for d_idx, day in enumerate(days):
                cy = y + row_height // 2
                self.ga_timetable_canvas.create_text(time_col_width // 2, cy, text=day, font=self.font_label, fill="#FFFFFF")

                x = time_col_width
                for h_idx in range(len(hours)):
                    x1, y1 = x, y
                    x2, y2 = x + col_width, y + row_height

                    cell_key = (d_idx, h_idx)
                    has_conflict = cell_key in room_lecturer_conflicts
                    cell_border_color = "#FF0000" if has_conflict else "#34495E"
                    cell_border_width = 3 if has_conflict else 1

                    self.ga_timetable_canvas.create_rectangle(x1, y1, x2, y2, fill="#ECF0F1", outline=cell_border_color, width=cell_border_width)

                    items = cell_map.get((d_idx, h_idx), [])
                    if items:
                        lecture_box_height = (row_height - 10) // len(items) if len(items) > 0 else row_height - 10
                        box_y = y1 + 5

                        for lecture_idx, it in enumerate(items):
                            course = it['course']
                            lecturer = it['lecturer']
                            room = it['room']

                            bg_color = "#3498DB" if lecture_idx % 2 == 0 else "#AED6F1"
                            text_fill = "#FFFFFF" if lecture_idx % 2 == 0 else "#1C2833"
                            border_color = "#2980B9" if lecture_idx % 2 == 0 else "#2E86C1"
                            self.ga_timetable_canvas.create_rectangle(
                                x1 + 2, box_y,
                                x2 - 2, box_y + lecture_box_height,
                                fill=bg_color,
                                outline=border_color,
                                width=1
                            )

                            lecture_text = f"{course} | {room}\n{lecturer}"

                            text_id = self.ga_timetable_canvas.create_text(
                                x1 + 8, box_y + 4,
                                text=lecture_text,
                                font=("Segoe UI", 8),
                                fill=text_fill,
                                anchor="nw",
                                width=col_width - 16
                            )

                            self.ga_timetable_canvas.tag_bind(text_id, "<Button-1>", lambda e, key=(d_idx, h_idx): self.on_ga_canvas_cell_click(key))

                            box_y += lecture_box_height

                    x += col_width
                y += row_height
        else:
            # Draw header row (day names as columns)
            x = time_col_width
            for d_idx, day in enumerate(days):
                cx = x + col_width // 2
                self.ga_timetable_canvas.create_text(cx, header_height // 2, text=day, font=self.font_label, fill="#FFFFFF")
                x += col_width

            # Draw time rows
            y = header_height
            for h_idx, hour in enumerate(hours):
                time_str = self._format_timeslot_range(Timeslot(0, h_idx))
                cy = y + row_height // 2
                self.ga_timetable_canvas.create_text(time_col_width // 2, cy, text=time_str, font=self.font_label, fill="#FFFFFF")

                x = time_col_width
                for d_idx in range(len(days)):
                    x1, y1 = x, y
                    x2, y2 = x + col_width, y + row_height

                    cell_key = (d_idx, h_idx)
                    has_conflict = cell_key in room_lecturer_conflicts
                    cell_border_color = "#FF0000" if has_conflict else "#34495E"
                    cell_border_width = 3 if has_conflict else 1

                    self.ga_timetable_canvas.create_rectangle(x1, y1, x2, y2, fill="#ECF0F1", outline=cell_border_color, width=cell_border_width)

                    items = cell_map.get((d_idx, h_idx), [])
                    if items:
                        lecture_box_height = (row_height - 10) // len(items) if len(items) > 0 else row_height - 10
                        box_y = y1 + 5

                        for lecture_idx, it in enumerate(items):
                            course = it['course']
                            lecturer = it['lecturer']
                            room = it['room']

                            bg_color = "#3498DB" if lecture_idx % 2 == 0 else "#AED6F1"
                            text_fill = "#FFFFFF" if lecture_idx % 2 == 0 else "#1C2833"
                            border_color = "#2980B9" if lecture_idx % 2 == 0 else "#2E86C1"
                            self.ga_timetable_canvas.create_rectangle(
                                x1 + 2, box_y,
                                x2 - 2, box_y + lecture_box_height,
                                fill=bg_color,
                                outline=border_color,
                                width=1
                            )

                            lecture_text = f"{course} | {room}\n{lecturer}"

                            text_id = self.ga_timetable_canvas.create_text(
                                x1 + 8, box_y + 4,
                                text=lecture_text,
                                font=("Segoe UI", 8),
                                fill=text_fill,
                                anchor="nw",
                                width=col_width - 16
                            )

                            self.ga_timetable_canvas.tag_bind(text_id, "<Button-1>", lambda e, key=(d_idx, h_idx): self.on_ga_canvas_cell_click(key))

                            box_y += lecture_box_height

                    x += col_width
                y += row_height

        # Update scroll region
        scroll_width = time_col_width + col_width * len(days)
        scroll_height = header_height + row_height * len(hours)
        self.ga_timetable_canvas.configure(scrollregion=(0, 0, scroll_width, scroll_height))

    def on_ga_canvas_cell_click(self, cell_key):
        """Handle GA canvas cell click."""
        details = self._ga_detailed_map.get(cell_key, []) if hasattr(self, '_ga_detailed_map') else []

        self.ga_results_text.configure(state=tk.NORMAL)
        self.ga_results_text.delete(1.0, tk.END)
        if not details:
            self.ga_results_text.insert(tk.END, "(No lectures in this slot)\n")
            self.ga_results_text.see('1.0')
            self.ga_results_text.configure(state=tk.DISABLED)
            return

        for course_name, lecturer_name, room_name, timeslot, hours_week in details:
            self.ga_results_text.insert(tk.END, f"Course: {course_name}\n")
            if hours_week is not None:
                self.ga_results_text.insert(tk.END, f"Lecturer: {lecturer_name} ({hours_week}h/week)\n")
            else:
                self.ga_results_text.insert(tk.END, f"Lecturer: {lecturer_name}\n")
            self.ga_results_text.insert(tk.END, f"Room: {room_name}\n")
            self.ga_results_text.insert(tk.END, f"When: {timeslot.get_day_name()} {self._format_timeslot_range(timeslot)}\n")
            self.ga_results_text.insert(tk.END, "-" * 40 + "\n")

        self.ga_results_text.see('1.0')
        self.ga_results_text.configure(state=tk.DISABLED)

    def display_ga_results(self, solution):
        """Display GA results in the GA Results tab."""
        self._ga_last_solution = solution
        self.ga_results_text.configure(state=tk.NORMAL)
        self.ga_results_text.delete(1.0, tk.END)
        
        try:
            self.build_ga_timetable_grid(solution)
        except Exception:
            pass
        
        if not solution:
            self.ga_results_text.insert(tk.END, "No solution found.\n")
            self.ga_results_text.see('1.0')
            self.ga_results_text.configure(state=tk.DISABLED)
            return
        
        is_valid = self.ga_algorithm.fitness_calculator.is_valid_solution(solution)
        fitness = solution.fitness if solution.fitness is not None else 0
        
        self.ga_results_text.insert(tk.END, "=" * 80 + "\n")
        self.ga_results_text.insert(tk.END, "GENETIC ALGORITHM - TIMETABLE RESULTS\n")
        self.ga_results_text.insert(tk.END, "=" * 80 + "\n\n")
        
        self.ga_results_text.insert(tk.END, f"Solution Status: {'VALID Solution (No Hard Clashes)' if is_valid else 'Invalid (Has Clashes)'}\n")
        self.ga_results_text.insert(tk.END, f"Fitness Score: {fitness:.2f}\n")
        self.ga_results_text.insert(tk.END, f"Generation Found: {self.ga_algorithm.generation}\n")
        self.ga_results_text.insert(tk.END, f"Total Lectures Scheduled: {len(solution.genes)}\n\n")
        
        # Count lectures per course
        course_counts = {}
        for course_name, lecturer_name, timeslot, room_name in solution.genes:
            if course_name not in course_counts:
                course_counts[course_name] = 0
            course_counts[course_name] += 1
        
        # Expected lectures per course
        expected_counts = {}
        for course in self.courses:
            total_lectures = sum(hours // 2 for hours in course.requirements.values())
            expected_counts[course.name] = total_lectures
        
        # Summary of all courses
        self.ga_results_text.insert(tk.END, "COURSE SUMMARY:\n")
        self.ga_results_text.insert(tk.END, "-" * 80 + "\n")
        for course in self.courses:
            scheduled = course_counts.get(course.name, 0)
            expected = expected_counts.get(course.name, 0)
            status = "✓" if scheduled == expected else "✗"
            self.ga_results_text.insert(tk.END, f"  {status} {course.name}: {scheduled}/{expected} lectures scheduled\n")
        self.ga_results_text.insert(tk.END, "\n")
        
        # Group by day
        by_day = {}
        for course_name, lecturer_name, timeslot, room_name in solution.genes:
            day = timeslot.get_day_name()
            if day not in by_day:
                by_day[day] = []
            by_day[day].append((course_name, lecturer_name, timeslot, room_name))
        
        day_order = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday"]
        
        # Detailed timetable by day
        self.ga_results_text.insert(tk.END, "DETAILED TIMETABLE:\n")
        self.ga_results_text.insert(tk.END, "=" * 80 + "\n\n")
        
        for day in day_order:
            if day not in by_day:
                self.ga_results_text.insert(tk.END, f"\n{day}:\n")
                self.ga_results_text.insert(tk.END, "-" * 80 + "\n")
                self.ga_results_text.insert(tk.END, "  (No lectures scheduled)\n")
                continue
            
            self.ga_results_text.insert(tk.END, f"\n{day}:\n")
            self.ga_results_text.insert(tk.END, "-" * 80 + "\n")
            
            day_lectures = sorted(by_day[day], key=lambda x: (x[2].hour, x[0]))
            
            for course_name, lecturer_name, timeslot, room_name in day_lectures:
                time_str = self._format_timeslot_range(timeslot)
                self.ga_results_text.insert(tk.END, f"  {time_str}: {course_name} | Lecturer: {lecturer_name} | Room: {room_name}\n")

        # Detect and display conflicts
        self.ga_results_text.insert(tk.END, "\n" + "=" * 80 + "\n")
        self.ga_results_text.insert(tk.END, "CONFLICT ANALYSIS:\n")
        self.ga_results_text.insert(tk.END, "=" * 80 + "\n\n")

        conflicts = self._detect_conflicts(solution)
        if conflicts:
            self.ga_results_text.insert(tk.END, f"Found {len(conflicts)} clash(es):\n\n")
            for conflict_type, details in conflicts:
                if conflict_type == "room":
                    room, timeslot, lectures = details
                    self.ga_results_text.insert(tk.END, f"ROOM CLASH: {room} at {timeslot.get_day_name()} {self._format_timeslot_range(timeslot)}\n")
                    for course, lecturer in lectures:
                        self.ga_results_text.insert(tk.END, f"  • {course} (Lecturer: {lecturer})\n")
                    self.ga_results_text.insert(tk.END, "\n")
                elif conflict_type == "lecturer":
                    lecturer, timeslot, courses = details
                    self.ga_results_text.insert(tk.END, f"LECTURER CLASH: {lecturer} at {timeslot.get_day_name()} {self._format_timeslot_range(timeslot)}\n")
                    for course in courses:
                        self.ga_results_text.insert(tk.END, f"  • {course}\n")
                    self.ga_results_text.insert(tk.END, "\n")
        else:
            self.ga_results_text.insert(tk.END, "No conflicts detected!\n")

        self.ga_results_text.insert(tk.END, "\n" + "=" * 80 + "\n")
        
        # Scroll to top
        self.ga_results_text.see("1.0")
        self.ga_results_text.configure(state=tk.DISABLED)
        """Setup Performance tab to plot fitness across generations."""
        # Top controls
        ctrl_frame = tk.Frame(self.performance_frame, bg=self.panel_bg)
        ctrl_frame.pack(fill=tk.X, padx=15, pady=10)

        tk.Button(
            ctrl_frame,
            text="🔄 Plot Latest Run",
            command=self.plot_performance,
            bg=self.button_color,
            fg=self.bg_color,
            font=self.font_button,
            relief=tk.FLAT,
            padx=10,
            pady=6,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=6)

        tk.Button(
            ctrl_frame,
            text="🧹 Clear",
            command=self.clear_performance_plot,
            bg=self.error_color,
            fg=self.bg_color,
            font=self.font_button,
            relief=tk.FLAT,
            padx=10,
            pady=6,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=6)

        # Option: show moving average
        self.smooth_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            ctrl_frame,
            text="Show moving average (window=5)",
            variable=self.smooth_var,
            bg=self.panel_bg,
            fg=self.text_color,
            selectcolor=self.panel_bg,
            activebackground=self.panel_bg,
            font=self.font_label,
        ).pack(side=tk.LEFT, padx=10)

        # Plot area
        plot_container = tk.Frame(self.performance_frame, bg=self.panel_bg, relief=tk.FLAT)
        plot_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        self._perf_fig = Figure(figsize=(6, 4), dpi=100)
        self._perf_ax = self._perf_fig.add_subplot(111)
        self._perf_ax.set_title('Best Fitness per Generation')
        self._perf_ax.set_xlabel('Generation')
        self._perf_ax.set_ylabel('Best Fitness')

        self._perf_canvas = FigureCanvasTkAgg(self._perf_fig, master=plot_container)
        self._perf_widget = self._perf_canvas.get_tk_widget()
        self._perf_widget.pack(fill=tk.BOTH, expand=True)
        try:
            toolbar = NavigationToolbar2Tk(self._perf_canvas, plot_container)
            toolbar.update()
        except Exception:
            pass

    def plot_performance(self):
        """Plot best fitness history from the last algorithm run."""
        self._perf_ax.clear()
        self._perf_ax.set_title('Best Fitness per Generation')
        self._perf_ax.set_xlabel('Generation')
        self._perf_ax.set_ylabel('Best Fitness')

        if not getattr(self, 'algorithm', None) or not getattr(self.algorithm, 'best_fitness_history', None):
            self._perf_ax.text(0.5, 0.5, 'No run data available. Run the algorithm first.', ha='center', va='center')
            self._perf_canvas.draw()
            return

        data = list(self.algorithm.best_fitness_history)
        gens = list(range(1, len(data) + 1))
        self._perf_ax.plot(gens, data, marker='o', linestyle='-', label='Best')

        if self.smooth_var.get() and len(data) >= 3:
            # simple moving average with window=5
            window = 5
            smoothed = []
            for i in range(len(data)):
                start = max(0, i - window // 2)
                end = min(len(data), i + window // 2 + 1)
                smoothed.append(sum(data[start:end]) / (end - start))
            self._perf_ax.plot(gens, smoothed, color='orange', linestyle='--', label='Moving Avg')

        self._perf_ax.grid(True, alpha=0.3)
        self._perf_ax.legend()
        self._perf_canvas.draw()

    def clear_performance_plot(self):
        try:
            self._perf_ax.clear()
            self._perf_canvas.draw()
        except Exception:
            pass

    def _format_timeslot_range(self, ts):
        """Format a Timeslot into a human-readable range, e.g. '8 am - 10 am'."""
        try:
            start = Timeslot.HOURS[ts.hour]
            end = start + 2

            def to_ampm(h):
                if h == 0:
                    return "12 am"
                if h == 12:
                    return "12 pm"
                if h > 12:
                    return f"{h-12} pm"
                return f"{h} am"

            return f"{to_ampm(start)} - {to_ampm(end)}"
        except Exception:
            return ts.get_hour_range() if hasattr(ts, 'get_hour_range') else str(ts)

    def build_timetable_grid(self, solution):
        """Populate the timetable grid (Canvas-based) from a Timetable solution.

        Grid columns are days (Sunday..Thursday). Rows are timeslot hour ranges (8-10, 10-12, ...).
        Each cell displays lectures with full information clearly visible.
        Cells with conflicts (room/lecturer clashes) are highlighted with red borders.
        """
        # Clear previous canvas
        self.timetable_canvas.delete("all")
        self.timetable_canvas.configure(scrollregion=(0, 0, 0, 0))

        days = Timeslot.DAYS
        days = Timeslot.DAYS
        hours = Timeslot.HOURS

        # Build cell map
        cell_map = {(d_idx, h_idx): [] for d_idx in range(len(days)) for h_idx in range(len(hours))}
        course_map = {c.name: c for c in getattr(self, 'courses', [])}
        if solution:
            for course_name, lecturer_name, timeslot, room_name in solution.genes:
                key = (timeslot.day, timeslot.hour)
                hours_week = None
                course_obj = course_map.get(course_name)
                if course_obj:
                    hours_week = course_obj.requirements.get(lecturer_name)
                cell_map[key].append({
                    'course': course_name,
                    'lecturer': lecturer_name,
                    'room': room_name,
                    'hours_week': hours_week,
                    'timeslot': timeslot,
                })

        # Store cell details for click handler
        self._detailed_map = {}
        for (d_idx, h_idx), items in cell_map.items():
            for it in items:
                self._detailed_map.setdefault((d_idx, h_idx), []).append(
                    (it['course'], it['lecturer'], it['room'], it['timeslot'], it['hours_week'])
                )

        # Detect conflicts: room clashes and lecturer clashes
        room_lecturer_conflicts = set()
        room_timeslot_map = {}
        lecturer_timeslot_map = {}

        if solution:
            for course_name, lecturer_name, timeslot, room_name in solution.genes:
                ts_key = (timeslot.day, timeslot.hour)

                # Track room usage per timeslot
                room_key = (room_name, ts_key)
                if room_key in room_timeslot_map:
                    room_timeslot_map[room_key].append((course_name, lecturer_name))
                    room_lecturer_conflicts.add(ts_key)
                else:
                    room_timeslot_map[room_key] = [(course_name, lecturer_name)]

                # Track lecturer usage per timeslot
                lecturer_key = (lecturer_name, ts_key)
                if lecturer_key in lecturer_timeslot_map:
                    lecturer_timeslot_map[lecturer_key].append(course_name)
                    room_lecturer_conflicts.add(ts_key)
                else:
                    lecturer_timeslot_map[lecturer_key] = [course_name]

            # Incorporate detailed clash info from the fitness calculator if present
            # This lets us highlight department and capacity clashes as well
            if hasattr(solution, 'clashes') and solution.clashes:
                for clash in solution.clashes:
                    try:
                        ts = clash.get('timeslot')
                        if ts and isinstance(ts, Timeslot):
                            key = (ts.day, ts.hour)
                            room_lecturer_conflicts.add(key)
                    except Exception:
                        # skip malformed clash entries
                        pass

        # Grid dimensions
        col_width = 280
        row_height = 120
        time_col_width = 100
        header_height = 40

        # Two rendering modes: times as columns (transpose_timetable=False) or days as columns (True)
        if not getattr(self, 'transpose_timetable', False):
            # Draw header row (time slots as columns)
            x = time_col_width
            for h_idx, hour in enumerate(hours):
                cx = x + col_width // 2
                time_str = self._format_timeslot_range(Timeslot(0, h_idx))
                self.timetable_canvas.create_text(cx, header_height // 2, text=time_str, font=self.font_label, fill="#FFFFFF")
                x += col_width

            # Draw day rows (days as rows)
            y = header_height
            for d_idx, day in enumerate(days):
                # Day label in the left column
                cy = y + row_height // 2
                self.timetable_canvas.create_text(time_col_width // 2, cy, text=day, font=self.font_label, fill="#FFFFFF")

                # Draw cells for this day (hours across)
                x = time_col_width
                for h_idx in range(len(hours)):
                    # Cell border
                    x1, y1 = x, y
                    x2, y2 = x + col_width, y + row_height

                    # Check if this cell has conflicts
                    cell_key = (d_idx, h_idx)
                    has_conflict = cell_key in room_lecturer_conflicts
                    cell_border_color = "#FF0000" if has_conflict else "#34495E"
                    cell_border_width = 3 if has_conflict else 1

                    # Blank cell background - light gray
                    self.timetable_canvas.create_rectangle(x1, y1, x2, y2, fill="#ECF0F1", outline=cell_border_color, width=cell_border_width)

                    # Cell content
                    items = cell_map.get((d_idx, h_idx), [])
                    if items:
                        # Draw separate boxes for each lecture with alternating background colors
                        lecture_box_height = (row_height - 10) // len(items) if len(items) > 0 else row_height - 10
                        box_y = y1 + 5

                        for lecture_idx, it in enumerate(items):
                            course = it['course']
                            lecturer = it['lecturer']
                            room = it['room']
                            hours_week = it.get('hours_week')

                            # Alternating background colors - blue and light blue for visual separation
                            bg_color = "#3498DB" if lecture_idx % 2 == 0 else "#AED6F1"
                            text_fill = "#FFFFFF" if lecture_idx % 2 == 0 else "#1C2833"
                            border_color = "#2980B9" if lecture_idx % 2 == 0 else "#2E86C1"
                            self.timetable_canvas.create_rectangle(
                                x1 + 2, box_y,
                                x2 - 2, box_y + lecture_box_height,
                                fill=bg_color,
                                outline=border_color,
                                width=1
                            )

                            # Format lecture info: Course | Room on first line, Lecturer on second
                            lecture_text = f"{course} | {room}\n{lecturer}"

                            # Draw text with contrasting color for maximum visibility
                            text_id = self.timetable_canvas.create_text(
                                x1 + 8, box_y + 4,
                                text=lecture_text,
                                font=("Segoe UI", 8),
                                fill=text_fill,
                                anchor="nw",
                                width=col_width - 16
                            )

                            # Bind click handler to lecture box
                            self.timetable_canvas.tag_bind(text_id, "<Button-1>", lambda e, key=(d_idx, h_idx): self.on_canvas_cell_click(key))

                            box_y += lecture_box_height

                    x += col_width
                y += row_height
        else:
            # Draw header row (day names as columns)
            x = time_col_width
            for d_idx, day in enumerate(days):
                cx = x + col_width // 2
                self.timetable_canvas.create_text(cx, header_height // 2, text=day, font=self.font_label, fill="#FFFFFF")
                x += col_width

            # Draw time column header and rows
            y = header_height
            for h_idx, hour in enumerate(hours):
                # Time slot label
                time_str = self._format_timeslot_range(Timeslot(0, h_idx))
                cy = y + row_height // 2
                self.timetable_canvas.create_text(time_col_width // 2, cy, text=time_str, font=self.font_label, fill="#FFFFFF")

                # Draw cells for this row
                x = time_col_width
                for d_idx in range(len(days)):
                    # Cell border
                    x1, y1 = x, y
                    x2, y2 = x + col_width, y + row_height

                    # Check if this cell has conflicts
                    cell_key = (d_idx, h_idx)
                    has_conflict = cell_key in room_lecturer_conflicts
                    cell_border_color = "#FF0000" if has_conflict else "#34495E"
                    cell_border_width = 3 if has_conflict else 1

                    # Blank cell background - light gray
                    self.timetable_canvas.create_rectangle(x1, y1, x2, y2, fill="#ECF0F1", outline=cell_border_color, width=cell_border_width)

                    # Cell content
                    items = cell_map.get((d_idx, h_idx), [])
                    if items:
                        # Draw separate boxes for each lecture with alternating background colors
                        lecture_box_height = (row_height - 10) // len(items) if len(items) > 0 else row_height - 10
                        box_y = y1 + 5

                        for lecture_idx, it in enumerate(items):
                            course = it['course']
                            lecturer = it['lecturer']
                            room = it['room']
                            hours_week = it.get('hours_week')

                            # Alternating background colors - blue and light blue for visual separation
                            bg_color = "#3498DB" if lecture_idx % 2 == 0 else "#AED6F1"
                            text_fill = "#FFFFFF" if lecture_idx % 2 == 0 else "#1C2833"
                            border_color = "#2980B9" if lecture_idx % 2 == 0 else "#2E86C1"
                            self.timetable_canvas.create_rectangle(
                                x1 + 2, box_y,
                                x2 - 2, box_y + lecture_box_height,
                                fill=bg_color,
                                outline=border_color,
                                width=1
                            )

                            # Format lecture info: Course | Room on first line, Lecturer on second
                            lecture_text = f"{course} | {room}\n{lecturer}"

                            # Draw text with contrasting color for maximum visibility
                            text_id = self.timetable_canvas.create_text(
                                x1 + 8, box_y + 4,
                                text=lecture_text,
                                font=("Segoe UI", 8),
                                fill=text_fill,
                                anchor="nw",
                                width=col_width - 16
                            )

                            # Bind click handler to lecture box
                            self.timetable_canvas.tag_bind(text_id, "<Button-1>", lambda e, key=(d_idx, h_idx): self.on_canvas_cell_click(key))

                            box_y += lecture_box_height

                    x += col_width
                y += row_height
            y += row_height

        # Update scroll region
        scroll_width = time_col_width + col_width * len(days)
        scroll_height = header_height + row_height * len(hours)
        self.timetable_canvas.configure(scrollregion=(0, 0, scroll_width, scroll_height))
        # Save layout for focus/scroll helpers
        self._grid_layout = {
            'col_width': col_width,
            'row_height': row_height,
            'time_col_width': time_col_width,
            'header_height': header_height,
            'scroll_width': scroll_width,
            'scroll_height': scroll_height,
            'days': days,
            'hours': hours
        }

    def on_canvas_cell_click(self, cell_key):
        """Handle clicks on canvas grid cells and show full details in the textual panel."""
        details = self._detailed_map.get(cell_key, []) if hasattr(self, '_detailed_map') else []

        # Make results area writable, update, then set back to read-only
        self.results_text.configure(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        if not details:
            self.results_text.insert(tk.END, "(No lectures in this slot)\n")
            self.results_text.see('1.0')
            self.results_text.configure(state=tk.DISABLED)
            return

        for course_name, lecturer_name, room_name, timeslot, hours_week in details:
            self.results_text.insert(tk.END, f"Course: {course_name}\n")
            if hours_week is not None:
                self.results_text.insert(tk.END, f"Lecturer: {lecturer_name} ({hours_week}h/week)\n")
            else:
                self.results_text.insert(tk.END, f"Lecturer: {lecturer_name}\n")
            self.results_text.insert(tk.END, f"Room: {room_name}\n")
            self.results_text.insert(tk.END, f"When: {timeslot.get_day_name()} {self._format_timeslot_range(timeslot)}\n")
            self.results_text.insert(tk.END, "-" * 40 + "\n")

        self.results_text.see('1.0')
        self.results_text.configure(state=tk.DISABLED)

    def _detect_conflicts(self, solution):
        """Detect and return all conflicts (room clashes and lecturer clashes)."""
        conflicts = []
        from collections import defaultdict

        # Check room clashes
        room_timeslot_map = defaultdict(list)
        for course_name, lecturer_name, timeslot, room_name in solution.genes:
            key = (room_name, timeslot)
            room_timeslot_map[key].append((course_name, lecturer_name))

        for (room_name, timeslot), lectures in room_timeslot_map.items():
            if len(lectures) > 1:
                conflicts.append(("room", (room_name, timeslot, lectures)))

        # Check lecturer clashes
        lecturer_timeslot_map = defaultdict(list)
        for course_name, lecturer_name, timeslot, room_name in solution.genes:
            key = (lecturer_name, timeslot)
            lecturer_timeslot_map[key].append(course_name)

        for (lecturer_name, timeslot), courses in lecturer_timeslot_map.items():
            if len(courses) > 1:
                conflicts.append(("lecturer", (lecturer_name, timeslot, courses)))

        return conflicts


    def toggle_timetable_orientation(self):
        """Toggle timetable orientation and rebuild the grid using last solution."""
        self.transpose_timetable = not getattr(self, 'transpose_timetable', False)
        # Rebuild grid with the last shown solution (if any)
        try:
            if getattr(self, '_last_solution', None) is not None:
                # call build directly to avoid rewriting textual output unnecessarily
                self.build_timetable_grid(self._last_solution)
            else:
                self.build_timetable_grid(None)
        except Exception:
            # Fallback: call display_results which updates both
            try:
                self.display_results(getattr(self, '_last_solution', None))
            except Exception:
                pass


    def setup_context_menu(self, widget):
        """Setup right-click context menu for copy-paste."""
        def show_menu(event):
            menu = tk.Menu(self.root, tearoff=0)
            menu.add_command(label="Copy", command=lambda: self.copy_text(widget))
            menu.add_command(label="Paste", command=lambda: self.paste_text(widget))
            menu.add_command(label="Cut", command=lambda: self.cut_text(widget))
            try:
                menu.tk_popup(event.x_root, event.y_root)
            finally:
                menu.grab_release()
        
        widget.bind("<Button-3>", show_menu)  # Right-click
        widget.bind("<Button-2>", show_menu)  # Middle-click (for some systems)
    
    def copy_text(self, widget):
        """Copy selected text to clipboard."""
        try:
            if widget.tag_ranges(tk.SEL):
                text = widget.get(tk.SEL_FIRST, tk.SEL_LAST)
                self.root.clipboard_clear()
                self.root.clipboard_append(text)
        except:
            pass
        return "break"
    
    def paste_text(self, widget):
        """Paste text from clipboard."""
        try:
            text = self.root.clipboard_get()
            widget.insert(tk.INSERT, text)
        except:
            pass
        return "break"
    
    def cut_text(self, widget):
        """Cut selected text to clipboard."""
        try:
            if widget.tag_ranges(tk.SEL):
                text = widget.get(tk.SEL_FIRST, tk.SEL_LAST)
                self.root.clipboard_clear()
                self.root.clipboard_append(text)
                widget.delete(tk.SEL_FIRST, tk.SEL_LAST)
        except:
            pass
        return "break"
    
    def add_lecturer(self):
        """Add a lecturer."""
        name = self.lecturer_entry.get().strip()
        if name:
            if any(l.name == name for l in self.lecturers):
                messagebox.showwarning("Warning", f"Lecturer '{name}' already exists.")
                return
            lecturer = Lecturer(name)
            self.lecturers.append(lecturer)
            self.lecturer_listbox.insert(tk.END, name)
            self.lecturer_entry.delete(0, tk.END)
        else:
            messagebox.showwarning("Warning", "Please enter a lecturer name.")
    
    def delete_lecturer(self):
        """Delete selected lecturer."""
        selection = self.lecturer_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a lecturer to delete.")
            return
        
        index = selection[0]
        lecturer_name = self.lecturer_listbox.get(index)
        
        self.lecturers = [l for l in self.lecturers if l.name != lecturer_name]
        self.lecturer_listbox.delete(index)
        
        courses_to_remove = []
        for course in self.courses:
            if lecturer_name in course.requirements:
                courses_to_remove.append(course)
        
        if courses_to_remove:
            course_names = [c.name for c in courses_to_remove]
            if messagebox.askyesno("Warning", 
                f"Lecturer '{lecturer_name}' is used in courses: {', '.join(course_names)}. "
                f"These courses will also be removed. Continue?"):
                for course in courses_to_remove:
                    self.courses.remove(course)
                    for i in range(self.course_listbox.size()):
                        if course.name in self.course_listbox.get(i):
                            self.course_listbox.delete(i)
                            break
    
    def add_lecturers_bulk(self):
        """Add multiple lecturers at once."""
        text = self.lecturer_bulk_entry.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Warning", "Please enter lecturer names.")
            return
        
        if ',' in text:
            names = [n.strip() for n in text.split(',')]
        else:
            names = [n.strip() for n in text.split('\n') if n.strip()]
        
        added_count = 0
        skipped_count = 0
        
        for name in names:
            if name:
                if any(l.name == name for l in self.lecturers):
                    skipped_count += 1
                    continue
                lecturer = Lecturer(name)
                self.lecturers.append(lecturer)
                self.lecturer_listbox.insert(tk.END, name)
                added_count += 1
        
        self.lecturer_bulk_entry.delete("1.0", tk.END)
        messagebox.showinfo("Info", f"Added {added_count} lecturer(s). {skipped_count} skipped (duplicates).")
    
    def add_room(self):
        """Add a room."""
        name = self.room_entry.get().strip()
        if name:
            if any(r.name == name for r in self.rooms):
                messagebox.showwarning("Warning", f"Room '{name}' already exists.")
                return
            room = Room(name)
            self.rooms.append(room)
            self.room_listbox.insert(tk.END, name)
            self.room_entry.delete(0, tk.END)
        else:
            messagebox.showwarning("Warning", "Please enter a room name.")
    
    def delete_room(self):
        """Delete selected room."""
        selection = self.room_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a room to delete.")
            return
        
        index = selection[0]
        room_name = self.room_listbox.get(index)
        
        self.rooms = [r for r in self.rooms if r.name != room_name]
        self.room_listbox.delete(index)
    
    def add_rooms_bulk(self):
        """Add multiple rooms at once."""
        text = self.room_bulk_entry.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Warning", "Please enter room names.")
            return
        
        if ',' in text:
            names = [n.strip() for n in text.split(',')]
        else:
            names = [n.strip() for n in text.split('\n') if n.strip()]
        
        added_count = 0
        skipped_count = 0
        
        for name in names:
            if name:
                if any(r.name == name for r in self.rooms):
                    skipped_count += 1
                    continue
                room = Room(name)
                self.rooms.append(room)
                self.room_listbox.insert(tk.END, name)
                added_count += 1
        
        self.room_bulk_entry.delete("1.0", tk.END)
        messagebox.showinfo("Info", f"Added {added_count} room(s). {skipped_count} skipped (duplicates).")
    
    def add_course(self):
        """Add a course."""
        name = self.course_name_entry.get().strip()
        offered_by = self.offered_dept_entry.get().strip()
        consumed_by_str = self.consumed_dept_entry.get().strip()
        requirements_str = self.requirements_entry.get("1.0", tk.END).strip()
        
        if not all([name, offered_by, consumed_by_str, requirements_str]):
            messagebox.showwarning("Warning", "Please fill all course fields.")
            return
        
        consumed_by = [d.strip() for d in consumed_by_str.split(',')]
        
        requirements = {}
        try:
            if ',' in requirements_str:
                req_list = requirements_str.split(',')
            else:
                req_list = [r.strip() for r in requirements_str.split('\n') if r.strip()]
            
            for req in req_list:
                req = req.strip()
                if ':' in req:
                    lecturer, hours = req.split(':', 1)
                    requirements[lecturer.strip()] = int(hours.strip())
        except Exception as e:
            messagebox.showerror("Error", f"Invalid requirements format. Use: Lecturer:Hours\nError: {str(e)}")
            return
        
        course = Course(name, offered_by, consumed_by, requirements)
        self.courses.append(course)
        
        display_text = f"{name} (Offered: {offered_by}, Consumed: {', '.join(consumed_by)})"
        self.course_listbox.insert(tk.END, display_text)
        
        self.course_name_entry.delete(0, tk.END)
        self.offered_dept_entry.delete(0, tk.END)
        self.consumed_dept_entry.delete(0, tk.END)
        self.requirements_entry.delete("1.0", tk.END)
    
    def add_courses_bulk(self):
        """Add multiple courses at once."""
        text = self.course_bulk_entry.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Warning", "Please enter course data.")
            return
        
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        added_count = 0
        error_count = 0
        errors = []
        
        for line_num, line in enumerate(lines, 1):
            try:
                # Format: CourseName|OfferedBy|ConsumedBy1,ConsumedBy2|Lecturer1:Hours1,Lecturer2:Hours2
                parts = line.split('|')
                if len(parts) != 4:
                    errors.append(f"Line {line_num}: Invalid format. Expected 4 parts separated by |")
                    error_count += 1
                    continue
                
                name = parts[0].strip()
                offered_by = parts[1].strip()
                consumed_by_str = parts[2].strip()
                requirements_str = parts[3].strip()
                
                if not all([name, offered_by, consumed_by_str, requirements_str]):
                    errors.append(f"Line {line_num}: All fields are required")
                    error_count += 1
                    continue
                
                # Parse consumed departments
                consumed_by = [d.strip() for d in consumed_by_str.split(',') if d.strip()]
                
                # Parse requirements
                requirements = {}
                if ',' in requirements_str:
                    req_list = requirements_str.split(',')
                else:
                    req_list = [r.strip() for r in requirements_str.split('\n') if r.strip()]
                
                for req in req_list:
                    req = req.strip()
                    if ':' in req:
                        lecturer, hours = req.split(':', 1)
                        requirements[lecturer.strip()] = int(hours.strip())
                
                if not requirements:
                    errors.append(f"Line {line_num}: No valid requirements found")
                    error_count += 1
                    continue
                
                # Check if course already exists
                if any(c.name == name for c in self.courses):
                    errors.append(f"Line {line_num}: Course '{name}' already exists")
                    error_count += 1
                    continue
                
                # Validate lecturers exist
                lecturer_names = {l.name for l in self.lecturers}
                for lecturer_name in requirements.keys():
                    if lecturer_name not in lecturer_names:
                        errors.append(f"Line {line_num}: Lecturer '{lecturer_name}' not found")
                        error_count += 1
                        break
                else:
                    # All lecturers valid, add course
                    course = Course(name, offered_by, consumed_by, requirements)
                    self.courses.append(course)
                    
                    display_text = f"{name} (Offered: {offered_by}, Consumed: {', '.join(consumed_by)})"
                    self.course_listbox.insert(tk.END, display_text)
                    added_count += 1
                    
            except ValueError as e:
                errors.append(f"Line {line_num}: Invalid number format - {str(e)}")
                error_count += 1
            except Exception as e:
                errors.append(f"Line {line_num}: Error - {str(e)}")
                error_count += 1
        
        self.course_bulk_entry.delete("1.0", tk.END)
        
        message = f"Added {added_count} course(s)."
        if error_count > 0:
            message += f"\n{error_count} error(s) occurred."
            if errors:
                message += "\n\nErrors:\n" + "\n".join(errors[:10])  # Show first 10 errors
                if len(errors) > 10:
                    message += f"\n... and {len(errors) - 10} more errors"
        
        if error_count > 0:
            messagebox.showerror("Bulk Add Results", message)
        else:
            messagebox.showinfo("Info", message)
    
    def delete_course(self):
        """Delete selected course."""
        selection = self.course_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a course to delete.")
            return
        
        index = selection[0]
        course_text = self.course_listbox.get(index)
        course_name = course_text.split(' (')[0]
        
        self.courses = [c for c in self.courses if c.name != course_name]
        self.course_listbox.delete(index)
    
    def clear_all_data(self):
        """Clear all entered data."""
        if not (self.lecturers or self.rooms or self.courses):
            messagebox.showinfo("Info", "No data to clear.")
            return
        
        # Ask for confirmation
        if messagebox.askyesno("Confirm", "Are you sure you want to clear all data?\n\nThis will remove:\n- All lecturers\n- All rooms\n- All courses"):
            # Clear data
            self.lecturers.clear()
            self.rooms.clear()
            self.courses.clear()
            
            # Clear listboxes
            self.lecturer_listbox.delete(0, tk.END)
            self.room_listbox.delete(0, tk.END)
            self.course_listbox.delete(0, tk.END)
            
            # Clear entry fields
            self.lecturer_entry.delete(0, tk.END)
            self.lecturer_bulk_entry.delete("1.0", tk.END)
            self.room_entry.delete(0, tk.END)
            self.room_bulk_entry.delete("1.0", tk.END)
            self.course_name_entry.delete(0, tk.END)
            self.offered_dept_entry.delete(0, tk.END)
            self.consumed_dept_entry.delete(0, tk.END)
            self.requirements_entry.delete("1.0", tk.END)
            
            messagebox.showinfo("Info", "All data cleared successfully!")
    
    def run_algorithm(self):
        """Run the Cultural Algorithm."""
        # Pre-run feasibility check: detect impossible scheduling scenarios
        feasible, diag = self._pre_run_feasibility_check()
        if not feasible:
            # Show diagnostic and offer to extend timeslots automatically
            msg_lines = ["Scheduling appears infeasible with current data:"]
            if diag.get('required_blocks') is not None:
                msg_lines.append(f"  - Required lecture blocks: {diag['required_blocks']}")
            if diag.get('available_slots') is not None:
                msg_lines.append(f"  - Available slots (timeslot × rooms): {diag['available_slots']}")
            if diag.get('capacity_issues'):
                msg_lines.append(f"  - Courses with no sufficiently large room: {len(diag['capacity_issues'])}")
                sample = ', '.join(diag['capacity_issues'][:5])
                if sample:
                    msg_lines.append(f"    Examples: {sample}")

            msg_lines.append("\nWould you like the GUI to add two evening timeslots (e.g. 18:00, 20:00) and retry?\n(This increases available slots and may resolve infeasibility.)")
            resp = messagebox.askyesno("Infeasible Schedule Detected", "\n".join(msg_lines))
            if resp:
                try:
                    self._extend_timeslots(2)
                    messagebox.showinfo("Timeslots Extended", "Added 2 evening timeslots. Please re-run the algorithm.")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to extend timeslots: {e}")
                return
            else:
                return
        if not self.courses:
            messagebox.showerror("Error", "Please add at least one course.")
            return
        
        if not self.lecturers:
            messagebox.showerror("Error", "Please add at least one lecturer.")
            return
        
        if not self.rooms:
            messagebox.showerror("Error", "Please add at least one room.")
            return
        
        lecturer_names = {l.name for l in self.lecturers}
        for course in self.courses:
            for lecturer_name in course.requirements.keys():
                if lecturer_name not in lecturer_names:
                    messagebox.showerror("Error", f"Lecturer '{lecturer_name}' in course '{course.name}' not found in lecturers list.")
                    return
        
        try:
            pop_size = int(self.pop_size_var.get())
            max_gen = int(self.max_gen_var.get())
        except:
            messagebox.showerror("Error", "Invalid parameter values.")
            return
        
        self.status_text.delete(1.0, tk.END)
        self.status_text.insert(tk.END, "Initializing algorithm...\n")
        self.root.update()
        
        try:
            self.algorithm = CulturalAlgorithm(
                self.courses,
                self.lecturers,
                self.rooms,
                population_size=pop_size,
                max_generations=max_gen
            )
            
            self.status_text.insert(tk.END, f"Population size: {pop_size}\n")
            self.status_text.insert(tk.END, f"Max generations: {max_gen}\n")
            self.status_text.insert(tk.END, f"Number of courses: {len(self.courses)}\n")
            self.status_text.insert(tk.END, f"Number of lecturers: {len(self.lecturers)}\n")
            self.status_text.insert(tk.END, f"Number of rooms: {len(self.rooms)}\n\n")
            
            # Show detailed data being used
            self.status_text.insert(tk.END, "Courses being processed:\n")
            for i, course in enumerate(self.courses, 1):
                total_hours = sum(course.requirements.values())
                total_lectures = total_hours // 2
                self.status_text.insert(tk.END, f"  {i}. {course.name} - {total_lectures} lectures\n")
            
            self.status_text.insert(tk.END, f"\nLecturers: {', '.join([l.name for l in self.lecturers])}\n")
            self.status_text.insert(tk.END, f"Rooms: {', '.join([r.name for r in self.rooms])}\n\n")
            self.status_text.insert(tk.END, "Running algorithm...\n\n")
            self.root.update()
            
            solution = self.run_algorithm_with_progress()
            self.display_results(solution)
            
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
            import traceback
            self.status_text.insert(tk.END, f"\nError: {traceback.format_exc()}")

    def _pre_run_feasibility_check(self):
        """Check simple feasibility before running the algorithm.

        Returns (feasible: bool, diag: dict)
        diag contains keys: required_blocks, available_slots, capacity_issues (list)
        """
        diag = {}
        # Count required lecture blocks (each gene = 2-hour lecture)
        required_blocks = 0
        for course in self.courses:
            for hours in course.requirements.values():
                if hours > 0:
                    required_blocks += hours // 2

        diag['required_blocks'] = required_blocks

        # Available slots = number of timeslots × number of rooms
        total_timeslots = len(Timeslot.get_all_timeslots())
        available_slots = total_timeslots * max(1, len(self.rooms))
        diag['available_slots'] = available_slots

        feasible = True
        if required_blocks > available_slots:
            feasible = False

        # Capacity issues: courses without any room large enough for estimated students
        capacity_issues = []
        # Build room capacities lookup if available
        room_caps = {r.name: getattr(r, 'capacity', None) for r in self.rooms}
        for course in self.courses:
            est_students = getattr(course, 'student_count', None)
            if est_students is None:
                est_students = len(course.consumed_by_departments) * 30

            # Is there any room with capacity >= est_students (or undefined capacity considered OK)?
            ok = False
            for cap in room_caps.values():
                if cap is None:
                    ok = True
                    break
                try:
                    if cap >= est_students:
                        ok = True
                        break
                except Exception:
                    ok = True
                    break

            if not ok:
                capacity_issues.append(course.name)

        diag['capacity_issues'] = capacity_issues
        if capacity_issues:
            feasible = False

        return feasible, diag

    def _extend_timeslots(self, add_count=2):
        """Extend Timeslot.HOURS by adding evening slots (appends to list).

        add_count: number of extra 2-hour blocks to append (increments by 2 hours each)
        """
        # Start from the last defined hour and add consecutive 2-hour blocks
        last = Timeslot.HOURS[-1] if Timeslot.HOURS else 16
        for i in range(add_count):
            last += 2
            Timeslot.HOURS.append(last)
    
    def run_algorithm_with_progress(self):
        """Run algorithm with progress updates."""
        self.algorithm.initialize()
        
        for gen in range(self.algorithm.max_generations):
            self.algorithm.evaluate_population()
            self.algorithm.population.sort_by_fitness()
            
            best_timetable = self.algorithm.population.get_timetables()[0]
            if self.algorithm.fitness_calculator.is_valid_solution(best_timetable):
                # If fitness==0 (no soft violations) stop; otherwise record hard-candidate and continue
                best_fitness = best_timetable.fitness if best_timetable.fitness is not None else float('-inf')
                if best_fitness == 0:
                    self.algorithm.solution_found = True
                    self.algorithm.solution = best_timetable
                    self.status_text.insert(tk.END, f"\nPerfect solution (no hard or soft violations) found at generation {gen + 1}!\n")
                    self.root.update()
                    return best_timetable
                else:
                    # record and continue searching for soft-violation-free solution
                    self.algorithm.hard_solution_found = True
                    self.algorithm.hard_solution = best_timetable.copy()
                    self.status_text.insert(tk.END, f"\nFound timetable with no hard-constraint clashes at generation {gen + 1}; continuing search for soft-constraint-free solution...\n")
                    self.root.update()
            
            best_fitness = best_timetable.fitness if best_timetable.fitness is not None else float('-inf')
            self.algorithm.best_fitness_history.append(best_fitness)

            # Stagnation detection: stop early if best fitness remains exactly the same
            # for `stagnation_limit` consecutive generations.
            if getattr(self.algorithm, 'best_fitness_so_far', None) is None:
                self.algorithm.best_fitness_so_far = best_fitness
                self.algorithm.generations_without_improvement = 0
            else:
                if best_fitness > self.algorithm.best_fitness_so_far:
                    self.algorithm.best_fitness_so_far = best_fitness
                    self.algorithm.generations_without_improvement = 0
                elif best_fitness == self.algorithm.best_fitness_so_far:
                    self.algorithm.generations_without_improvement = getattr(self.algorithm, 'generations_without_improvement', 0) + 1
                else:
                    # Best fitness decreased compared to historical best; do not count as progress
                    pass

            if getattr(self.algorithm, 'generations_without_improvement', 0) >= getattr(self.algorithm, 'stagnation_limit', 0):
                self.status_text.insert(tk.END, f"\nStopping early due to stagnation at generation {gen + 1} (best fitness = {best_fitness:.2f})\n")
                self.root.update()
                # record solution and return current best
                self.algorithm.solution = best_timetable
                return best_timetable
            
            if gen % 10 == 0:
                self.status_text.insert(tk.END, f"Generation {gen + 1}: Best Fitness = {best_fitness:.2f}\n")
                self.root.update()
            
            new_population = Population()
            
            elite_count = int(self.algorithm.population_size * self.algorithm.elite_percentage)
            elite = self.algorithm.population.get_best(elite_count)
            for timetable in elite:
                new_population.add_timetable(timetable.copy())
            
            acceptance_count = int(self.algorithm.population_size * self.algorithm.acceptance_percentage)
            accepted = self.algorithm.population.get_best(acceptance_count)
            for timetable in accepted:
                self.algorithm.belief_space.update_from_timetable(timetable, self.algorithm.courses_dict)
            
            while new_population.size() < self.algorithm.population_size:
                parent1 = self.algorithm.tournament_selection()
                parent2 = self.algorithm.tournament_selection()
                
                child1, child2 = self.algorithm.day_based_crossover(parent1, parent2)
                
                child1 = self.algorithm.belief_influenced_mutation(child1)
                child2 = self.algorithm.belief_influenced_mutation(child2)
                
                self.algorithm.fitness_calculator.calculate_fitness(child1)
                self.algorithm.fitness_calculator.calculate_fitness(child2)
                
                new_population.add_timetable(child1)
                if new_population.size() < self.algorithm.population_size:
                    new_population.add_timetable(child2)
            
            self.algorithm.population = new_population
            self.algorithm.generation = gen + 1
        
        self.algorithm.population.sort_by_fitness()
        return self.algorithm.population.get_timetables()[0] if self.algorithm.population.size() > 0 else None
    
    def display_results(self, solution):
        """Display the results."""
        # Remember last solution so orientation toggle can rebuild
        self._last_solution = solution
        # Refresh textual and grid views
        # Make results area writable for updates, we'll set it back to read-only afterwards
        self.results_text.configure(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        # Update grid (clears when solution is None)
        try:
            self.build_timetable_grid(solution)
        except Exception:
            # If grid build fails, continue with textual output
            pass
        
        if not solution:
            self.results_text.insert(tk.END, "No solution found.\n")
            self.results_text.see('1.0')
            self.results_text.configure(state=tk.DISABLED)
            return
        
        is_valid = self.algorithm.fitness_calculator.is_valid_solution(solution)
        fitness = solution.fitness if solution.fitness is not None else 0
        
        self.results_text.insert(tk.END, "=" * 80 + "\n")
        self.results_text.insert(tk.END, "TIMETABLE RESULTS\n")
        self.results_text.insert(tk.END, "=" * 80 + "\n\n")
        
        self.results_text.insert(tk.END, f"Solution Status: {'VALID SOLUTION (No Clashes)' if is_valid else 'Invalid (Has Clashes)'}\n")
        self.results_text.insert(tk.END, f"Fitness Score: {fitness:.2f}\n")
        self.results_text.insert(tk.END, f"Generation Found: {self.algorithm.generation}\n")
        self.results_text.insert(tk.END, f"Total Lectures Scheduled: {len(solution.genes)}\n\n")
        
        # Count lectures per course
        course_counts = {}
        for course_name, lecturer_name, timeslot, room_name in solution.genes:
            if course_name not in course_counts:
                course_counts[course_name] = 0
            course_counts[course_name] += 1
        
        # Expected lectures per course
        expected_counts = {}
        for course in self.courses:
            total_lectures = sum(hours // 2 for hours in course.requirements.values())
            expected_counts[course.name] = total_lectures
        
        # Summary of all courses
        self.results_text.insert(tk.END, "COURSE SUMMARY:\n")
        self.results_text.insert(tk.END, "-" * 80 + "\n")
        for course in self.courses:
            scheduled = course_counts.get(course.name, 0)
            expected = expected_counts.get(course.name, 0)
            status = "✓" if scheduled == expected else "✗"
            self.results_text.insert(tk.END, f"  {status} {course.name}: {scheduled}/{expected} lectures scheduled\n")
        self.results_text.insert(tk.END, "\n")
        
        # Group by day
        by_day = {}
        for course_name, lecturer_name, timeslot, room_name in solution.genes:
            day = timeslot.get_day_name()
            if day not in by_day:
                by_day[day] = []
            by_day[day].append((course_name, lecturer_name, timeslot, room_name))
        
        day_order = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday"]
        
        # Detailed timetable by day
        self.results_text.insert(tk.END, "DETAILED TIMETABLE:\n")
        self.results_text.insert(tk.END, "=" * 80 + "\n\n")
        
        for day in day_order:
            if day not in by_day:
                self.results_text.insert(tk.END, f"\n{day}:\n")
                self.results_text.insert(tk.END, "-" * 80 + "\n")
                self.results_text.insert(tk.END, "  (No lectures scheduled)\n")
                continue
            
            self.results_text.insert(tk.END, f"\n{day}:\n")
            self.results_text.insert(tk.END, "-" * 80 + "\n")
            
            day_lectures = sorted(by_day[day], key=lambda x: (x[2].hour, x[0]))  # Sort by hour, then course name
            
            for course_name, lecturer_name, timeslot, room_name in day_lectures:
                time_str = self._format_timeslot_range(timeslot)
                self.results_text.insert(tk.END, f"  {time_str}: {course_name} | Lecturer: {lecturer_name} | Room: {room_name}\n")

        # Detect and display conflicts
        self.results_text.insert(tk.END, "\n" + "=" * 80 + "\n")
        self.results_text.insert(tk.END, "CONFLICT ANALYSIS:\n")
        self.results_text.insert(tk.END, "=" * 80 + "\n\n")

        # Prefer detailed clash records produced by the fitness calculator when available
        detailed_clashes = getattr(solution, 'clashes', None)
        if detailed_clashes:
            self.results_text.insert(tk.END, f"Found {len(detailed_clashes)} clash(es):\n\n")
            # Prepare mapping from text tags to timeslots for click-to-focus
            self._clash_tag_map = {}
            for i, c in enumerate(detailed_clashes, 1):
                ctype = c.get('type')
                msg = c.get('message') or str(c)
                ts = c.get('timeslot')
                # Compose a short label
                if ctype == 'room_time_conflict':
                    label = f"[{i}] ROOM: {c.get('room')} at {ts.get_day_name()} {self._format_timeslot_range(ts)}"
                elif ctype == 'lecturer_time_conflict':
                    label = f"[{i}] LECTURER: {c.get('lecturer')} at {ts.get_day_name()} {self._format_timeslot_range(ts)}"
                elif ctype == 'department_conflict':
                    pair = c.get('course_pair')
                    label = f"[{i}] DEPT CONFLICT: {pair[0]} & {pair[1]} at {ts.get_day_name()} {self._format_timeslot_range(ts)}"
                elif ctype == 'capacity_violation':
                    label = f"[{i}] CAPACITY: {c.get('course')} in {c.get('room')} ({c.get('estimated_students')}/{c.get('room_capacity')}) at {ts.get_day_name()} {self._format_timeslot_range(ts)}"
                else:
                    label = f"[{i}] {msg}"

                start_index = self.results_text.index(tk.END)
                self.results_text.insert(tk.END, label + "\n")
                end_index = self.results_text.index(tk.END)
                tag = f"clash_{i}"
                self.results_text.tag_add(tag, start_index, end_index)
                self.results_text.tag_config(tag, foreground=self.button_color)
                # Bind click on the tag to focus the canvas on the timeslot
                def _make_handler(tag_name):
                    return lambda e: self._on_clash_tag_click(tag_name)

                self.results_text.tag_bind(tag, "<Button-1>", _make_handler(tag))
                # Store mapping
                if isinstance(ts, Timeslot):
                    self._clash_tag_map[tag] = (ts.day, ts.hour)
                else:
                    # Fallback: no timeslot
                    self._clash_tag_map[tag] = None
                # Also include details below
                self.results_text.insert(tk.END, f"    Details: {msg}\n\n")
        else:
            # Fallback to quick detector if no detailed clashes exist
            conflicts = self._detect_conflicts(solution)
            if conflicts:
                self.results_text.insert(tk.END, f"Found {len(conflicts)} clash(es):\n\n")
                for conflict_type, details in conflicts:
                    if conflict_type == "room":
                        room, timeslot, lectures = details
                        self.results_text.insert(tk.END, f"ROOM CLASH: {room} at {timeslot.get_day_name()} {self._format_timeslot_range(timeslot)}\n")
                        for course, lecturer in lectures:
                            self.results_text.insert(tk.END, f"  • {course} (Lecturer: {lecturer})\n")
                        self.results_text.insert(tk.END, "\n")
                    elif conflict_type == "lecturer":
                        lecturer, timeslot, courses = details
                        self.results_text.insert(tk.END, f"LECTURER CLASH: {lecturer} at {timeslot.get_day_name()} {self._format_timeslot_range(timeslot)}\n")
                        for course in courses:
                            self.results_text.insert(tk.END, f"  • {course}\n")
                        self.results_text.insert(tk.END, "\n")
            else:
                self.results_text.insert(tk.END, "No conflicts detected!\n")

        # Keep a mapping for the grid click handler: (day_idx, hour_idx) -> list of tuples
        try:
            # Store detailed map with hours_week for click handler
            course_map = {c.name: c for c in getattr(self, 'courses', [])}
            self._detailed_map = {}
            for course_name, lecturer_name, timeslot, room_name in solution.genes:
                key = (timeslot.day, timeslot.hour)
                hours_week = None
                course_obj = course_map.get(course_name)
                if course_obj:
                    hours_week = course_obj.requirements.get(lecturer_name)
                self._detailed_map.setdefault(key, []).append((course_name, lecturer_name, room_name, timeslot, hours_week))
        except Exception:
            self._detailed_map = {}
        
        self.results_text.insert(tk.END, "\n" + "=" * 80 + "\n")
        
        # Scroll to top
        self.results_text.see("1.0")
        # Set results area back to read-only
        self.results_text.configure(state=tk.DISABLED)

    def _on_clash_tag_click(self, tag_name):
        """Handler when a clash line in results is clicked. Scrolls and flashes the cell."""
        try:
            cell = getattr(self, '_clash_tag_map', {}).get(tag_name)
            if not cell:
                return
            # cell is (day_idx, hour_idx)
            self._focus_and_flash_cell(cell)
        except Exception:
            pass

    def _focus_and_flash_cell(self, cell_key):
        """Scroll the canvas to show the given cell and flash it briefly.

        cell_key: (day_idx, hour_idx)
        """
        layout = getattr(self, '_grid_layout', None)
        if not layout:
            return

        day_idx, hour_idx = cell_key
        col_width = layout['col_width']
        row_height = layout['row_height']
        time_col_width = layout['time_col_width']
        header_height = layout['header_height']
        scroll_w = layout['scroll_width']
        scroll_h = layout['scroll_height']
        days = layout['days']
        hours = layout['hours']

        # Compute cell x1,y1 coordinates (non-transposed mode used in build)
        # Note: build_timetable_grid supports two orientations; we'll compute both possibilities
        if not getattr(self, 'transpose_timetable', False):
            x1 = time_col_width + day_idx * col_width
            y1 = header_height + hour_idx * row_height
        else:
            x1 = time_col_width + hour_idx * col_width
            y1 = header_height + day_idx * row_height

        x2 = x1 + col_width
        y2 = y1 + row_height

        # Scroll so the cell is roughly centered in view
        try:
            # Avoid division by zero
            if scroll_w > 0:
                fx = max(0.0, min(1.0, (x1 - col_width) / scroll_w))
                self.timetable_canvas.xview_moveto(fx)
            if scroll_h > 0:
                fy = max(0.0, min(1.0, (y1 - row_height) / scroll_h))
                self.timetable_canvas.yview_moveto(fy)
        except Exception:
            pass

        # Draw flash rectangle overlay
        try:
            flash_id = self.timetable_canvas.create_rectangle(x1+2, y1+2, x2-2, y2-2, outline="#FFFF00", width=4)
            # Remove after 900ms
            self.timetable_canvas.after(900, lambda: self.timetable_canvas.delete(flash_id))
        except Exception:
            pass

    def setup_performance_tab(self):
        """Setup Performance tab to show two plots per algorithm (best + average)."""
        ctrl_frame = tk.Frame(self.performance_frame, bg=self.panel_bg)
        ctrl_frame.pack(fill=tk.X, padx=15, pady=8)

        tk.Button(
            ctrl_frame,
            text="🔄 Plot CA (best & avg)",
            command=self.plot_performance,
            bg=self.button_color,
            fg=self.button_fg,
            font=self.font_button,
            relief=tk.FLAT,
            padx=10,
            pady=6,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=6)

        tk.Button(
            ctrl_frame,
            text="🔄 Plot GA (best & avg)",
            command=self.plot_ga_performance,
            bg=self.button_color,
            fg=self.button_fg,
            font=self.font_button,
            relief=tk.FLAT,
            padx=10,
            pady=6,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=6)

        tk.Button(
            ctrl_frame,
            text="🔁 Plot Both",
            command=self.plot_all_performance,
            bg=self.accent_bg,
            fg=self.button_fg,
            font=self.font_button,
            relief=tk.FLAT,
            padx=10,
            pady=6,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=6)

        tk.Button(
            ctrl_frame,
            text="🧹 Clear",
            command=self.clear_performance_plot,
            bg=self.error_color,
            fg=self.button_fg,
            font=self.font_button,
            relief=tk.FLAT,
            padx=10,
            pady=6,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=6)

        # Option: show moving average
        self.smooth_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            ctrl_frame,
            text="Show moving average (window=5)",
            variable=self.smooth_var,
            bg=self.panel_bg,
            fg=self.text_color,
            selectcolor=self.panel_bg,
            activebackground=self.panel_bg,
            font=self.font_label,
        ).pack(side=tk.LEFT, padx=10)

        # Plot area: 2x2 grid (CA best, CA avg, GA best, GA avg)
        plot_container = tk.Frame(self.performance_frame, bg=self.panel_bg)
        plot_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        self._perf_fig = Figure(figsize=(10, 6), dpi=100)
        axs = self._perf_fig.subplots(2, 2)
        self._perf_ax_ca_best = axs[0, 0]
        self._perf_ax_ca_avg = axs[1, 0]
        self._perf_ax_ga_best = axs[0, 1]
        self._perf_ax_ga_avg = axs[1, 1]

        self._perf_ax_ca_best.set_title('CA - Best Fitness')
        self._perf_ax_ca_best.set_xlabel('Generation')
        self._perf_ax_ca_best.set_ylabel('Best Fitness')

        self._perf_ax_ca_avg.set_title('CA - Average Fitness')
        self._perf_ax_ca_avg.set_xlabel('Generation')
        self._perf_ax_ca_avg.set_ylabel('Average Fitness')

        self._perf_ax_ga_best.set_title('GA - Best Fitness')
        self._perf_ax_ga_best.set_xlabel('Generation')
        self._perf_ax_ga_best.set_ylabel('Best Fitness')

        self._perf_ax_ga_avg.set_title('GA - Average Fitness')
        self._perf_ax_ga_avg.set_xlabel('Generation')
        self._perf_ax_ga_avg.set_ylabel('Average Fitness')

        self._perf_canvas = FigureCanvasTkAgg(self._perf_fig, master=plot_container)
        self._perf_widget = self._perf_canvas.get_tk_widget()
        self._perf_widget.pack(fill=tk.BOTH, expand=True)
        try:
            toolbar = NavigationToolbar2Tk(self._perf_canvas, plot_container)
            toolbar.update()
        except Exception:
            pass

    def plot_performance(self):
        """Plot both CA best and average fitness histories."""
        try:
            self._perf_ax_ca_best.clear()
            self._perf_ax_ca_avg.clear()

            if not getattr(self, 'algorithm', None):
                self._perf_ax_ca_best.text(0.5, 0.5, 'No CA algorithm instance. Run CA first.', transform=self._perf_ax_ca_best.transAxes, ha='center')
                self._perf_ax_ca_avg.text(0.5, 0.5, 'No CA algorithm instance. Run CA first.', transform=self._perf_ax_ca_avg.transAxes, ha='center')
                self._perf_canvas.draw()
                return

            best = getattr(self.algorithm, 'best_fitness_history', []) or []
            avg = getattr(self.algorithm, 'avg_fitness_history', []) or []

            if not best and not avg:
                self._perf_ax_ca_best.text(0.5, 0.5, 'No CA run data available. Run CA first.', transform=self._perf_ax_ca_best.transAxes, ha='center')
                self._perf_ax_ca_avg.text(0.5, 0.5, 'No CA run data available. Run CA first.', transform=self._perf_ax_ca_avg.transAxes, ha='center')
                self._perf_canvas.draw()
                return

            gens_b = list(range(1, len(best) + 1)) if best else []
            gens_a = list(range(1, len(avg) + 1)) if avg else []

            if best:
                self._perf_ax_ca_best.plot(gens_b, best, marker='o', linestyle='-', color='blue', label='CA Best')
            if self.smooth_var.get() and len(best) >= 3:
                window = 5
                sm = [sum(best[max(0, i - window // 2):min(len(best), i + window // 2 + 1)]) / (min(len(best), i + window // 2 + 1) - max(0, i - window // 2)) for i in range(len(best))]
                self._perf_ax_ca_best.plot(gens_b, sm, linestyle='--', color='lightblue', label='CA Best MA')

            if avg:
                self._perf_ax_ca_avg.plot(gens_a, avg, marker='s', linestyle='-', color='navy', label='CA Avg')
            if self.smooth_var.get() and len(avg) >= 3:
                window = 5
                sm2 = [sum(avg[max(0, i - window // 2):min(len(avg), i + window // 2 + 1)]) / (min(len(avg), i + window // 2 + 1) - max(0, i - window // 2)) for i in range(len(avg))]
                self._perf_ax_ca_avg.plot(gens_a, sm2, linestyle='--', color='lightsteelblue', label='CA Avg MA')

            self._perf_ax_ca_best.grid(True, alpha=0.3)
            self._perf_ax_ca_best.legend()
            self._perf_ax_ca_avg.grid(True, alpha=0.3)
            self._perf_ax_ca_avg.legend()
            self._perf_canvas.draw()
        except Exception as e:
            print('Error in plot_performance:', e)

    def plot_ga_performance(self):
        """Plot both GA best and average fitness histories."""
        try:
            self._perf_ax_ga_best.clear()
            self._perf_ax_ga_avg.clear()

            if not getattr(self, 'ga_algorithm', None):
                self._perf_ax_ga_best.text(0.5, 0.5, 'No GA algorithm instance. Run GA first.', transform=self._perf_ax_ga_best.transAxes, ha='center')
                self._perf_ax_ga_avg.text(0.5, 0.5, 'No GA algorithm instance. Run GA first.', transform=self._perf_ax_ga_avg.transAxes, ha='center')
                self._perf_canvas.draw()
                return

            best = getattr(self.ga_algorithm, 'best_fitness_history', []) or []
            avg = getattr(self.ga_algorithm, 'avg_fitness_history', []) or []

            if not best and not avg:
                self._perf_ax_ga_best.text(0.5, 0.5, 'No GA run data available. Run GA first.', transform=self._perf_ax_ga_best.transAxes, ha='center')
                self._perf_ax_ga_avg.text(0.5, 0.5, 'No GA run data available. Run GA first.', transform=self._perf_ax_ga_avg.transAxes, ha='center')
                self._perf_canvas.draw()
                return

            gens_b = list(range(1, len(best) + 1)) if best else []
            gens_a = list(range(1, len(avg) + 1)) if avg else []

            if best:
                self._perf_ax_ga_best.plot(gens_b, best, marker='o', linestyle='-', color='green', label='GA Best')
            if self.smooth_var.get() and len(best) >= 3:
                window = 5
                sm = [sum(best[max(0, i - window // 2):min(len(best), i + window // 2 + 1)]) / (min(len(best), i + window // 2 + 1) - max(0, i - window // 2)) for i in range(len(best))]
                self._perf_ax_ga_best.plot(gens_b, sm, linestyle='--', color='lightgreen', label='GA Best MA')

            if avg:
                self._perf_ax_ga_avg.plot(gens_a, avg, marker='s', linestyle='-', color='darkgreen', label='GA Avg')
            if self.smooth_var.get() and len(avg) >= 3:
                window = 5
                sm2 = [sum(avg[max(0, i - window // 2):min(len(avg), i + window // 2 + 1)]) / (min(len(avg), i + window // 2 + 1) - max(0, i - window // 2)) for i in range(len(avg))]
                self._perf_ax_ga_avg.plot(gens_a, sm2, linestyle='--', color='lightgreen', label='GA Avg MA')

            self._perf_ax_ga_best.grid(True, alpha=0.3)
            self._perf_ax_ga_best.legend()
            self._perf_ax_ga_avg.grid(True, alpha=0.3)
            self._perf_ax_ga_avg.legend()
            self._perf_canvas.draw()
        except Exception as e:
            print('Error in plot_ga_performance:', e)

    def clear_performance_plot(self):
        try:
            self._perf_ax_ca_best.clear()
            self._perf_ax_ca_avg.clear()
            self._perf_ax_ga_best.clear()
            self._perf_ax_ga_avg.clear()
            self._perf_canvas.draw()
        except Exception:
            pass

    def plot_all_performance(self):
        """Plot both CA and GA performances."""
        self.plot_performance()
        self.plot_ga_performance()

    def setup_ga_tab(self):
        """Setup Genetic Algorithm tab."""
        # Parameters frame
        params_frame = tk.LabelFrame(
            self.ga_frame,
            text="⚙️  Genetic Algorithm Parameters",
            font=self.font_heading,
            bg=self.panel_bg,
            fg=self.button_color,
            padx=15,
            pady=15,
            relief=tk.FLAT,
            borderwidth=2
        )
        params_frame.pack(fill=tk.X, padx=20, pady=15)
        
        # Parameter grid
        param_grid = tk.Frame(params_frame, bg=self.panel_bg)
        param_grid.pack(fill=tk.X)
        
        # Population size
        tk.Label(param_grid, text="Population Size:", bg=self.panel_bg, fg=self.text_color, font=self.font_label).grid(row=0, column=0, padx=10, pady=8, sticky=tk.W)
        self.ga_pop_size_var = tk.StringVar(value="100")
        pop_entry = tk.Entry(param_grid, textvariable=self.ga_pop_size_var, width=15, font=self.font_label, bg=self.bg_color, fg=self.text_color, relief=tk.FLAT, bd=2)
        pop_entry.grid(row=0, column=1, padx=10, pady=8)
        
        # Max generations
        tk.Label(param_grid, text="Max Generations:", bg=self.panel_bg, fg=self.text_color, font=self.font_label).grid(row=0, column=2, padx=10, pady=8, sticky=tk.W)
        self.ga_max_gen_var = tk.StringVar(value="1000")
        gen_entry = tk.Entry(param_grid, textvariable=self.ga_max_gen_var, width=15, font=self.font_label, bg=self.bg_color, fg=self.text_color, relief=tk.FLAT, bd=2)
        gen_entry.grid(row=0, column=3, padx=10, pady=8)
        
        # Mutation rate
        tk.Label(param_grid, text="Mutation Rate:", bg=self.panel_bg, fg=self.text_color, font=self.font_label).grid(row=1, column=0, padx=10, pady=8, sticky=tk.W)
        self.ga_mut_rate_var = tk.StringVar(value="0.05")
        mut_entry = tk.Entry(param_grid, textvariable=self.ga_mut_rate_var, width=15, font=self.font_label, bg=self.bg_color, fg=self.text_color, relief=tk.FLAT, bd=2)
        mut_entry.grid(row=1, column=1, padx=10, pady=8)
        
        # Run button
        run_btn = tk.Button(
            self.ga_frame,
            text="▶️  RUN GENETIC ALGORITHM",
            command=self.run_ga_algorithm,
            bg=self.button_color,
            fg=self.button_fg,
            font=("Segoe UI", 12, "bold"),
            relief=tk.FLAT,
            padx=30,
            pady=12,
            cursor="hand2",
            activebackground=self.button_hover,
            activeforeground=self.button_fg
        )
        run_btn.pack(pady=15)
        
        # Progress/Status
        status_frame = tk.LabelFrame(
            self.ga_frame,
            text="📊 Progress & Status",
            font=self.font_heading,
            bg=self.panel_bg,
            fg=self.button_color,
            padx=10,
            pady=10,
            relief=tk.FLAT,
            borderwidth=2
        )
        status_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(10, 20))
        
        self.ga_status_text = scrolledtext.ScrolledText(
            status_frame,
            height=20,
            font=("Courier", 9),
            bg=self.bg_color,
            fg=self.text_color,
            relief=tk.FLAT,
            bd=2,
            wrap=tk.WORD
        )
        self.ga_status_text.pack(fill=tk.BOTH, expand=True)

    def run_ga_algorithm(self):
        """Run the Genetic Algorithm."""
        if not self.courses:
            messagebox.showerror("Error", "Please add at least one course.")
            return
        
        if not self.lecturers:
            messagebox.showerror("Error", "Please add at least one lecturer.")
            return
        
        if not self.rooms:
            messagebox.showerror("Error", "Please add at least one room.")
            return
        
        lecturer_names = {l.name for l in self.lecturers}
        for course in self.courses:
            for lecturer_name in course.requirements.keys():
                if lecturer_name not in lecturer_names:
                    messagebox.showerror("Error", f"Lecturer '{lecturer_name}' in course '{course.name}' not found in lecturers list.")
                    return
        
        try:
            pop_size = int(self.ga_pop_size_var.get())
            max_gen = int(self.ga_max_gen_var.get())
            mut_rate = float(self.ga_mut_rate_var.get())
        except:
            messagebox.showerror("Error", "Invalid parameter values.")
            return
        
        self.ga_status_text.delete(1.0, tk.END)
        self.ga_status_text.insert(tk.END, "Initializing Genetic Algorithm...\n")
        self.root.update()
        
        try:
            self.ga_algorithm = GeneticAlgorithm(
                self.courses,
                self.lecturers,
                self.rooms,
                population_size=pop_size,
                max_generations=max_gen,
                mutation_rate=mut_rate
            )
            
            self.ga_status_text.insert(tk.END, f"Population size: {pop_size}\n")
            self.ga_status_text.insert(tk.END, f"Max generations: {max_gen}\n")
            self.ga_status_text.insert(tk.END, f"Mutation rate: {mut_rate}\n")
            self.ga_status_text.insert(tk.END, f"Number of courses: {len(self.courses)}\n")
            self.ga_status_text.insert(tk.END, f"Number of lecturers: {len(self.lecturers)}\n")
            self.ga_status_text.insert(tk.END, f"Number of rooms: {len(self.rooms)}\n\n")
            self.ga_status_text.insert(tk.END, "Running GA...\n\n")
            self.root.update()
            
            solution = self.run_ga_with_progress()
            
            # Display results in GA Results tab
            self.display_ga_results(solution)
            
            # Switch to GA Results tab
            self.notebook.select(4)  # Tab index 4 is GA Results
            
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
            import traceback
            self.ga_status_text.insert(tk.END, f"\nError: {traceback.format_exc()}")

    def run_ga_with_progress(self):
        """Run GA with progress updates."""
        self.ga_algorithm.initialize()
        
        for gen in range(self.ga_algorithm.max_generations):
            self.ga_algorithm.evaluate_population()
            self.ga_algorithm.population.sort_by_fitness()
            
            best_timetable = self.ga_algorithm.population.get_timetables()[0]
            if self.ga_algorithm.fitness_calculator.is_valid_solution(best_timetable):
                best_fitness = best_timetable.fitness if best_timetable.fitness is not None else float('-inf')
                if best_fitness == 0:
                    self.ga_algorithm.solution_found = True
                    self.ga_algorithm.solution = best_timetable
                    self.ga_status_text.insert(tk.END, f"\nPerfect solution found at generation {gen + 1}!\n")
                    self.root.update()
                    return best_timetable
                else:
                    self.ga_algorithm.hard_solution_found = True
                    self.ga_algorithm.hard_solution = best_timetable.copy()
                    self.ga_status_text.insert(tk.END, f"\nFound timetable with no hard-constraint clashes at generation {gen + 1}; continuing...\n")
                    self.root.update()
            
            best_fitness = best_timetable.fitness if best_timetable.fitness is not None else float('-inf')
            self.ga_algorithm.best_fitness_history.append(best_fitness)

            if getattr(self.ga_algorithm, 'best_fitness_so_far', None) is None:
                self.ga_algorithm.best_fitness_so_far = best_fitness
                self.ga_algorithm.generations_without_improvement = 0
            else:
                if best_fitness > self.ga_algorithm.best_fitness_so_far:
                    self.ga_algorithm.best_fitness_so_far = best_fitness
                    self.ga_algorithm.generations_without_improvement = 0
                elif best_fitness == self.ga_algorithm.best_fitness_so_far:
                    self.ga_algorithm.generations_without_improvement = getattr(self.ga_algorithm, 'generations_without_improvement', 0) + 1

            if getattr(self.ga_algorithm, 'generations_without_improvement', 0) >= getattr(self.ga_algorithm, 'stagnation_limit', 30):
                self.ga_status_text.insert(tk.END, f"\nStopping early due to stagnation at generation {gen + 1}\n")
                self.root.update()
                self.ga_algorithm.solution = best_timetable
                return best_timetable
            
            if gen % 10 == 0:
                self.ga_status_text.insert(tk.END, f"Generation {gen + 1}: Best Fitness = {best_fitness:.2f}\n")
                self.root.update()
            
            new_population = Population()
            
            elite_count = int(self.ga_algorithm.population_size * self.ga_algorithm.elite_percentage)
            elite = self.ga_algorithm.population.get_best(elite_count)
            for timetable in elite:
                new_population.add_timetable(timetable.copy())
            
            while new_population.size() < self.ga_algorithm.population_size:
                parent1 = self.ga_algorithm.tournament_selection()
                parent2 = self.ga_algorithm.tournament_selection()
                
                child1, child2 = self.ga_algorithm.day_based_crossover(parent1, parent2)
                
                child1 = self.ga_algorithm.simple_mutation(child1)
                child2 = self.ga_algorithm.simple_mutation(child2)
                
                self.ga_algorithm.fitness_calculator.calculate_fitness(child1)
                self.ga_algorithm.fitness_calculator.calculate_fitness(child2)
                
                new_population.add_timetable(child1)
                if new_population.size() < self.ga_algorithm.population_size:
                    new_population.add_timetable(child2)
            
            self.ga_algorithm.population = new_population
            self.ga_algorithm.generation = gen + 1
        
        self.ga_algorithm.population.sort_by_fitness()
        if self.ga_algorithm.hard_solution_found and self.ga_algorithm.hard_solution is not None:
            return self.ga_algorithm.hard_solution
        return self.ga_algorithm.population.get_timetables()[0] if self.ga_algorithm.population.size() > 0 else None

def main():
    root = tk.Tk()
    app = TimetableGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
