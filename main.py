"""Start the desktop companion application."""
import tkinter as tk

from ui.app import TaskbarHelperApp


def main() -> None:
    """Create the Tk root and start the assistant event loop."""
    root = tk.Tk()
    TaskbarHelperApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
