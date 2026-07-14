@router.post("/", response_model=ClientResponse)
async def create_client(
    client_data: ClientCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ca)
) -> Any:
    """Create a new client for the CA"""
    try:
        # Check if financial year exists
        if client_data.financial_year:
            fy = db.query(FYMaster).filter(FYMaster.year == client_data.financial_year).first()
            if not fy:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Financial year {client_data.financial_year} not found"
                )
        
        client, password = ClientService.create_client(db, current_user, client_data)
        
        # Send credentials email if requested
        if client_data.send_credentials:
            email_sent = await EmailService.send_client_credentials(
                email=client.email,
                name=client.name,
                username=client.username,
                password=password,
                ca_name=current_user.name or "CA Firm"
            )
            
            if email_sent:
                print(f"✅ Credentials sent to {client.email}")
            else:
                print(f"⚠️ Failed to send credentials to {client.email}")
        
        return client
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )