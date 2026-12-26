import os
import tempfile

from django.contrib.auth.models import User
from django.test import TestCase

from items.models import Item

PEN = {
    'name': 'Pen', 'description': 'Blue', 'price': 2.5,
    'quantity': 4, 'category': 'office', 'product_id': 'P1',
}


class LoginRequiredTests(TestCase):

    def setUp(self):
        # The views write to files/update.csv, so work in a temporary folder.
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder.name)
        os.mkdir('files')
        with open('files/update.csv', 'w') as file:
            file.write('product_id,name,updated_at,qty_change,qty_available,old_price,new_price,updated_by\n')

        User.objects.create_user('asha', password='a-long-test-password')

    def sign_in(self):
        response = self.client.post('/login/', {'username': 'asha', 'password': 'a-long-test-password'})
        self.assertEqual(response.status_code, 200)
        return {'HTTP_AUTHORIZATION': 'Token ' + response.json()['token']}

    def test_signed_out_requests_are_refused(self):
        Item.objects.create(**PEN)
        send = {'content_type': 'application/json'}
        responses = [
            self.client.get('/item/'),
            self.client.post('/item/', {**PEN, 'product_id': 'P2'}, **send),
            self.client.delete('/item/'),
            self.client.get('/item/P1/'),
            self.client.put('/item/P1/', {**PEN, 'quantity': 0}, **send),
            self.client.delete('/item/P1/'),
            self.client.get('/updates/'),
        ]
        self.assertEqual([r.status_code for r in responses], [401] * 7)
        self.assertEqual(Item.objects.get().quantity, 4)

    def test_wrong_password_and_wrong_token_are_refused(self):
        response = self.client.post('/login/', {'username': 'asha', 'password': 'wrong'})
        self.assertEqual(response.status_code, 400)
        response = self.client.get('/item/', HTTP_AUTHORIZATION='Token wrong')
        self.assertEqual(response.status_code, 401)

    def test_signed_in_user_can_manage_items(self):
        token = self.sign_in()
        send = {'content_type': 'application/json', **token}
        self.assertEqual(self.client.post('/item/', PEN, **send).status_code, 201)
        self.assertEqual(self.client.get('/item/', **token).json()[0]['name'], 'Pen')
        self.assertEqual(self.client.put('/item/P1/', {**PEN, 'quantity': 9}, **send).status_code, 200)
        self.assertEqual(self.client.get('/item/P1/', **token).json()['quantity'], 9)
        self.assertEqual(self.client.get('/updates/', **token).json()['updates'][0]['qty_change'], '5')
        self.assertEqual(self.client.delete('/item/P1/', **token).status_code, 204)
        self.assertEqual(Item.objects.count(), 0)
