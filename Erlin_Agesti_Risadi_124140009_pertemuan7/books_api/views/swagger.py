from pyramid.response import Response


def swagger_ui(request):
    return Response('''<!doctype html><html lang="id"><head><meta charset="utf-8">
<title>BooksAPI - Swagger UI</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.17.14/swagger-ui.css">
</head><body><div id="swagger-ui"></div>
<script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.17.14/swagger-ui-bundle.js"></script>
<script>SwaggerUIBundle({url:'/openapi.json',dom_id:'#swagger-ui',deepLinking:true});</script>
</body></html>''', content_type='text/html', charset='utf-8')


def openapi(request):
    fields = {
        'Category': {'name': {'type':'string','minLength':2,'maxLength':100,'example':'Novel'},
                     'description': {'type':'string','nullable':True,'maxLength':500}},
        'Book': {'category_id': {'type':'integer','minimum':1,'example':1},
                 'title': {'type':'string','minLength':2,'maxLength':150,'example':'Pemrograman Web'},
                 'author': {'type':'string','minLength':2,'maxLength':100,'example':'Erlin Agesti Risadi'},
                 'isbn': {'type':'string','minLength':5,'maxLength':20,'example':'9781234567891'}}}
    schemas, paths = {}, {}
    def ref(name):
        return {'$ref':'#/components/schemas/'+name}
    def response(name, array=False):
        schema = {'type':'array','items':ref(name)} if array else ref(name)
        return {'description':'Berhasil','content':{'application/json':{'schema':schema}}}
    for resource, name in [('categories','Category'),('books','Book')]:
        props = fields[name]
        required = ['name'] if name == 'Category' else list(props)
        schemas[name+'Create'] = {'type':'object','properties':props,'required':required,'additionalProperties':False}
        schemas[name+'Update'] = {'type':'object','properties':props,'additionalProperties':False}
        output = dict(props, id={'type':'integer'}, created_at={'type':'string','format':'date-time'}, updated_at={'type':'string','format':'date-time'})
        if name == 'Book':
            output['is_active'] = {'type':'boolean'}
        schemas[name] = {'type':'object','properties':output}
        base = '/api/v1/'+resource
        for method, detail, status, label in [('get',False,'200','Daftar'),('post',False,'201','Tambah'),('get',True,'200','Detail'),('put',True,'200','Ubah'),('delete',True,'204','Hapus')]:
            path = base + ('/{id}' if detail else '')
            op = {'tags':[resource], 'summary':label+' '+name,'responses':{status: {'description':'Tidak ada konten'} if status=='204' else response(name,method=='get' and not detail)}}
            if detail:
                op['parameters']=[{'name':'id','in':'path','required':True,'schema':{'type':'integer','minimum':1}}]
                op['responses']['404']={'description':'Data tidak ditemukan'}
            if method in ('post','put'):
                op['requestBody']={'required':True,'content':{'application/json':{'schema':ref(name+('Create' if method=='post' else 'Update'))}}}
                op['responses']['400']={'description':'Validasi gagal'}
                op['responses']['409']={'description':'Konflik data'}
            if method=='delete' and name=='Category':
                op['responses']['409']={'description':'Kategori masih digunakan'}
            paths.setdefault(path,{})[method]=op
    return {'openapi':'3.0.3','info':{'title':'BooksAPI','version':'1.0.0','description':'REST API Manajemen Perpustakaan - Praktikum 7'},'servers':[{'url':'/'}],'paths':paths,'components':{'schemas':schemas}}
