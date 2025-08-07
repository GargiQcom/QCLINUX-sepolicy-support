import os
import sys

if_definition = {}
rules = []
interface_rules = {}

def search_interfaces(tcontext,tclass,perms):
    for interface in interface_rules.keys():
        for rule in interface_rules[interface]:
            secondspace = rule.find(" ", rule.find(" "))
            colon = rule.find(':')
            lastspace = rule.find(" ", colon)
            if tcontext in rule[secondspace+1:colon] and tclass == rule[colon+1:lastspace] and perms in rule[lastspace+1:-1]:
                print(interface+"\n\t"+rule)

def expand_definition(interface):
    d = if_definition[interface].split("\n")
    for i in range(len(d)):
        d[i] = d[i].strip()
    for i in d:
        n = i.find("(")
        if (n > 0) and (i[:n] in if_definition.keys()) and (i[:n]!="gen_require"):
            expand_definition(i[:n])
        elif i.startswith('type_change') or i.startswith('type_member') or i.startswith('allow') or i.startswith('roleattribute') or i.startswith('dontaudit') or i.startswith('typeattribute') or i.startswith('role') or i.startswith('type_transition') or i.startswith('range_transition'):
            rules.append(i)
        elif 'allow' in i:
            rules.append(i[i.find("allow"):i.find(";")+1])
        else:
            continue

def create_def_database():
    with open('all_interface.txt','r') as all_if:
        definition = ""
        if_name = ""
        for line in all_if:
            if line.startswith('interface') or line.startswith('template') or line.startswith('define'):
                start = line.find("`")
                end = line.find("'")
                if_name = line[start+1:end]
                definition = ""
            definition += line
            if if_name.endswith('template'):
                continue
            if_definition[if_name] = definition
    all_if.close()

def create_interface_file(if_files):
    with open('all_interface.txt', 'w') as all_if:
        for files in if_files:
            with open(files,'r') as f:
                for line in f:
                    if line.startswith('#'):
                        continue
                    all_if.write(line)
            f.close()
    all_if.close()

if __name__ == "__main__":
    modules_path = "./modules/"
    spt_path = "./support/"
    modules = os.listdir(modules_path)
    spt = [s for s in os.listdir(spt_path) if s.endswith('patterns.spt')]
    files = []
    for module in modules:
        if os.path.isdir(modules_path+module):
            cur_files = os.listdir(modules_path+module)
            for i in range(len(cur_files)):
                if cur_files[i].endswith('.if'):
                        files.append(modules_path+module+'/'+cur_files[i])

    for i in range(len(spt)):
        files.append(spt_path+spt[i])

    create_interface_file(files)

    create_def_database()
    
    for interface in if_definition.keys():
        rules = []
        expand_definition(interface)
        interface_rules[interface] = rules

    if len(sys.argv) < 3:
        print("Use Correct Options")
    elif sys.argv[1]=='-find_rules' and len(sys.argv)>2:
        for i in range(2,len(sys.argv)):
            print(sys.argv[i])
            for j in interface_rules[sys.argv[i]]:
                print("\t"+j)
    elif sys.argv[1]=='-find_interfaces' and len(sys.argv)>4:
        for i in range(4,len(sys.argv)):
            search_interfaces(sys.argv[2],sys.argv[3],sys.argv[i])