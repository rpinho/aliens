from search import *
fetch({'cpapir':tap('cadc',"SELECT TOP 300 * FROM ivoa.obscore WHERE obs_collection='OMM' AND "+point),'cfht':tap('cadc',"SELECT TOP 30 * FROM ivoa.obscore WHERE obs_collection='CFHT' AND "+point)})
