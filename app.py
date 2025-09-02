def app(environ, start_response):
    start_response('200 OK', [('Content-Type', 'text/html')])
    return ['Hello, world!']
if __name__ == '__main__':
    try:
        from wsgiref.simple_server import make_server
        httpd = make_server('', 3333, app())
        print('Serving on port 3333...')
        httpd.serve_forever()
    except KeyboardInterrupt:
        print('Goodbye!')


# def helloWorld(self):
#     response.status = '200 OK'
#     response