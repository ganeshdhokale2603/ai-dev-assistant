import { ComponentFixture, TestBed } from '@angular/core/testing';

import { TicketSummaryCardComponent } from './ticket-summary-card.component';

describe('TicketSummaryCardComponent', () => {
  let component: TicketSummaryCardComponent;
  let fixture: ComponentFixture<TicketSummaryCardComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [TicketSummaryCardComponent]
    })
    .compileComponents();
    
    fixture = TestBed.createComponent(TicketSummaryCardComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
