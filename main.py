import os
import sys
ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from GUI.app import SantoriniApp
def main():
    SantoriniApp().run()
if __name__ == "__main__":
    main()
