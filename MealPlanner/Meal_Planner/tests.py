#from django.test import TestCase

# Create your tests here.
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.urls import reverse
from .models import FoodCard


class MealPlannerSmokeTests(TestCase):
    def setUp(self):
        self.client = Client()
        tiny_gif = (
            b"\x47\x49\x46\x38\x39\x61\x01\x00"
            b"\x01\x00\x80\x00\x00\x00\x00\x00"
            b"\xff\xff\xff\x21\xf9\x04\x00\x00"
            b"\x00\x00\x00\x2c\x00\x00\x00\x00"
            b"\x01\x00\x01\x00\x00\x02\x02\x4c"
            b"\x01\x00\x3b"
        )
        self.food_card = FoodCard.objects.create(
            title="Test Salad",
            description="A healthy test salad.",
            proteins=5,
            fats=2,
            carbohydrates=10,
            category="salads",
            image=SimpleUploadedFile(
                "test_image.gif", tiny_gif, content_type="image/gif"
            ),
        )

    def test_food_card_creation(self):
        self.assertEqual(FoodCard.objects.count(), 1)
        self.assertEqual(self.food_card.title, "Test Salad")
        self.assertEqual(self.food_card.proteins, 5)
        self.assertEqual(self.food_card.fats, 2)
        self.assertEqual(self.food_card.carbohydrates, 10)

    def test_home_page_loading(self):
        response = self.client.get(reverse("main"))
        self.assertEqual(response.status_code, 200)

    def test_category_pages_loading(self):
        for category in ["entries", "salads", "appetizers", "desserts", "drinks"]:
            response = self.client.get(reverse("category", args=[category]))
            self.assertEqual(response.status_code, 200)
        salads_response = self.client.get(reverse("category", args=["salads"]))
        self.assertContains(salads_response, "Test Salad")

    def test_random_meal_ajax_endpoint(self):
        response = self.client.get(reverse("random_meal"))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("result", data)
        self.assertEqual(len(data["result"]), 1)

    def test_add_and_clear_cart_session(self):
        add_response = self.client.post(
            reverse("add_cart", args=[self.food_card.pk])
        )
        self.assertEqual(add_response.status_code, 302)
        self.assertEqual(
            self.client.session.get("cart"), {str(self.food_card.pk): 1}
        )

        clear_response = self.client.post(reverse("clear_cart"))
        self.assertEqual(clear_response.status_code, 302)
        self.assertEqual(self.client.session.get("cart"), {})