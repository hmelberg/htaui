import anvil.facebook.auth
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users
import anvil.server


@anvil.server.callable
def _str2model(model, tabs=None, levels=False):
    
    rows = model.splitlines()
    # if start with numberswith periods, assume it is level info
    # example: 1.2.4 sick means forth node child of first node child of root(first node)
    
    if '.' in rows[2].split(' ')[0]:
      rows = [(row.split(' ', 1)) for row in rows]
      rows = rows.sort()
      rows = [' '*row[0].count('.')*4+row[1] for row in rows]
    
    # if start with numberswith w/o periods, assume number is number of tabs
    # elif rows[1].split(' ')[0][0].isnumeric():
    #   rows = [' '*(row.split(' ')[0].count('.')*4)+row.split(' ')[1] for row in rows]
      
               
    # substitute tab with space    
    if tabs:
        indent=[4*(len(row) - len(row.lstrip(' '))) for row in rows]
    else: 
        indent=[len(row) - len(row.lstrip(' ')) for row in rows]
         
    #delete comment rows and split rows with semicolon
    newrows=[]
    for row in rows:
        if row.startswith('#'):
            row=''
        if ';' in row:
            indent=len(row)-len(row.lstrip())
            lines = row.split(';')

            for line in lines:
                newrow=' '*indent + line.strip()
                newrows.append(newrow)
        else:
            newrows.append(row)
    rows=newrows
    
    # remove empty lines
    rows = [row for row in rows if row.strip()!='']
    
    previous_indent=0
    all_nodes=[]
    all_data={}
    
    for row in rows:
        indent=len(row)-len(row.lstrip())
        row=row.strip()
        
        #subtree
        if (row.startswith('subtree')) and (indent>0):
            subtree = [node for node in all_nodes if node.startswith(row)]
            renamed = [node.replace('subtree', path) for node in subtree]
            all_nodes.extend(renamed)
            #print('hei')
            previous_indent=indent
        else:
            if indent==0:
                path=row
            elif indent > previous_indent:
                path=path+'.'+row
            elif indent < previous_indent:
                
                go_back=int((previous_indent - indent)/4)
                #print(go_back, previous_indent,  indent)
        
                path=path.rsplit('.',go_back+1)[0] + '.' +  row
            elif indent == previous_indent:
                path=path.rsplit('.',1)[0] + '.' + row
            previous_indent=indent
            #print(path)
            all_nodes.append(path)
            path = path.split('=')[0]
    # umbrella.sun.p=0.9
    structural_nodes=[]
    for node in all_nodes:
        if '=' in node:
            structure, data = node.split('=')
            structure=structure.strip()
            data=data.strip()
            node_id, attr = structure.rsplit('.',1)
            if node_id in all_data:
                all_data[node_id].update({attr:data})
            else:
                all_data[node_id]={}
                all_data[node_id].update({attr:data})
                
        else:
            structural_nodes.append(node)
            
    return structural_nodes, all_data