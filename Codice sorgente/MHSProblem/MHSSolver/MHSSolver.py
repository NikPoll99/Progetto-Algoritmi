import sys
from os.path import exists, join
from C1Algorithm import execute_main_algorithm_for_matrix

def main():
    name = sys.argv[1]
    path = sys.argv[2]
    if not exists(path):
        print("Path '{}' not exists.".format(path))
        sys.exit()
    joined_path = join(path,name+".matrix")
    if not exists(joined_path):
        print("Path '{}' not exists.".format(joined_path))
        sys.exit()
    execute_main_algorithm_for_matrix(name,path)

if __name__ == "__main__":
    main()