import sys
from C3Permutations import C3Permutations
from os.path import exists, join

def main():
    name = sys.argv[1]
    path = sys.argv[2]
    n_perm_str = sys.argv[3]
    if not exists(path):
        print("Path '{}' not exists.".format(path))
        sys.exit()
    joined_path = join(path,name+".matrix")
    if not exists(joined_path):
        print("Path '{}' not exists.".format(joined_path))
        sys.exit()
    if not n_perm_str.isdigit():
        print("Third argument must be a number.")
        sys.exit()
    permutator = C3Permutations(name,path,int(n_perm_str))
    permutator.execute_permutator()

if __name__ == "__main__":
    main()