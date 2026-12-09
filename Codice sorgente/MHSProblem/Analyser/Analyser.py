import sys
from C3Analysis import execute_analysis
from os.path import exists

def main():
    name = sys.argv[1]
    path = sys.argv[2]
    if not exists(path):
        print("Path '{}' not exists.".format(path))
        sys.exit()
    execute_analysis(name,path,verbose=1)

if __name__ == "__main__":
    main()