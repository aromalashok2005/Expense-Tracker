from django.shortcuts import render,get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from transactions.serializer import ExpenseSerializer

from transactions.models import Expense

from rest_framework import permissions,authentication

from transactions.permissions import IsOwner

# Create your views here.
class ExpenseListCreateView(APIView):
    # authentication_classes=[authentication.BasicAuthentication]
    authentication_classes=[authentication.TokenAuthentication]
    permission_classes=[permissions.IsAuthenticated]   
    def get(self,request):
            auth_user=request.user
            qs = Expense.objects.filter(owner=auth_user)
            serializer_instance = ExpenseSerializer(qs,many=True)
            return Response(serializer_instance.data)
    
    def post(self,request):
        form_data = request.data
        auth_user=request.user
        serializer_intance = ExpenseSerializer(data=form_data)
        if serializer_intance.is_valid():
            serializer_intance.save(owner=auth_user)#create
            return Response(serializer_intance.data)
        else:
            return Response(serializer_intance.errors)

class ExpenseRetreveUpdatedelete(APIView):
    # authentication_classes=[authentication.BasicAuthentication]
    authentication_classes=[authentication.TokenAuthentication]
    permission_classes=[permissions.IsAuthenticated]
    permission_classes = [IsOwner]
    def get(self,request,pk=None):
        qs=get_object_or_404(Expense,id=pk)
        self.check_object_permissions(request,qs)

        serialzer_instance = ExpenseSerializer(qs)
        return Response(serialzer_instance.data)

    def put(self,request,pk=None):
        qs = get_object_or_404(Expense,id=pk)
        self.check_object_permissions(request,qs)

        form_data = request.data
        serializer_instance = ExpenseSerializer(data=form_data,instance=qs)
        if serializer_instance.is_valid():
            serializer_instance.save()#update
            return Response(serializer_instance.data)
        else:
            return Response(serializer_instance.errors)

    def delete(self,request,pk=None):
        qs = get_object_or_404(Expense,id=pk)
        self.check_object_permissions(request,qs)
        qs.delete()
        return Response({"message":"deleted..."})

from datetime import datetime
from django.db.models import Sum

class ExpenseSummaryView(APIView):


    # authentication_classes =[authentication.BasicAuthentication]
    authentication_classes=[authentication.TokenAuthentication]
    permission_classes=[permissions.IsAuthenticated]

    def get(self,request):

        auth_user_expenses = Expense.objects.filter(owner=request.user)

        response_data={
            "todays_total":0,
            "monthly_total":0
        }

        cur_date = datetime.today().date()

        todays_total=auth_user_expenses.filter(created_at__date = cur_date).values("amount").aggregate(total=Sum("amount")).get("total")

        #todays_total=3200

        response_data["todays_total"]=todays_total

        #month
        cur_month=datetime.today().month
        cur_year=datetime.today().year

        monthly_total=auth_user_expenses.filter(created_at__year=cur_year,created_at__month=cur_month).values("amount").aggregate(total=Sum("amount")).get("total")

        response_data["monthly_total"]=monthly_total

        monthly_summary=auth_user_expenses.filter(created_at__year=cur_year,created_at__month=cur_month).values("category").annotate(total=Sum("amount"))

        response_data["monthly_summary"]=monthly_summary
        
        

        return Response(response_data)


from rest_framework.parsers import MultiPartParser,FormParser
from rest_framework import status
from transactions.services import scan_bill

class BillScanView(APIView):

    authentication_classes=[authentication.TokenAuthentication]

    permission_classes = [permissions.IsAuthenticated]

    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):

        bill_image = request.FILES.get("bill_image")

        if not bill_image:
            return Response(
                {"error": "Please upload a bill image"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:

            data = scan_bill(bill_image)

            """
            "data":{"amount":1010.0,"category":"Bills","payment_method":null,"title":"Electricity Bill"}
            """

            serializer_instance=ExpenseSerializer(data=data)

            if serializer_instance.is_valid():
                serializer_instance.save(owner=request.user)
                return Response({
                "message": "Bill scanned successfully",
                "data": data
            })

            else:
                return Response(serializer_instance.errors)

        except Exception as e:

            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )